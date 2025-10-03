from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import config
from app.models.user import db, User, UserActivity
from app.services.receipt_analyzer import ReceiptAnalyzer
from app.services.advanced_analytics import AdvancedAnalytics
from app.services.data_visualizer import DataVisualizer
from app.services.ml_recommender import MLRecommender
from app.services.cache import cache, cached  # NEW: Cache integration
from datetime import datetime
import os
from werkzeug.utils import secure_filename
import json
import time

# Custom template filters
def register_template_filters(app):
    """Register custom Jinja2 template filters"""
    
    def max_key(dictionary):
        """Jinja2 filter to get the key with the maximum value from a dictionary"""
        if not dictionary or not isinstance(dictionary, dict):
            return None
        try:
            return max(dictionary, key=dictionary.get)
        except (ValueError, TypeError):
            return None
    
    def format_kg(value):
        """Format weight in kilograms with proper rounding"""
        if value is None:
            return "N/A"
        try:
            return f"{float(value):.1f} kg"
        except (ValueError, TypeError):
            return "N/A"
    
    def format_percentage(value):
        """Format percentage values"""
        if value is None:
            return "N/A"
        try:
            return f"{float(value):.1f}%"
        except (ValueError, TypeError):
            return "N/A"
    
    def get_item_safe(dictionary, key, default="N/A"):
        """Safely get item from dictionary with default"""
        if not dictionary or not isinstance(dictionary, dict):
            return default
        return dictionary.get(key, default)
    
    def to_json(value):
        """Convert value to JSON string"""
        try:
            return json.dumps(value)
        except:
            return "{}"
    
    # Register all filters
    app.jinja_env.filters['max_key'] = max_key
    app.jinja_env.filters['format_kg'] = format_kg
    app.jinja_env.filters['format_percentage'] = format_percentage
    app.jinja_env.filters['get_item_safe'] = get_item_safe
    app.jinja_env.filters['to_json'] = to_json

# Security middleware for production
class SecurityHeaders:
    """Add security headers to all responses"""
    
    def __init__(self, app):
        self.app = app
        self.app.after_request(self.add_security_headers)
    
    def add_security_headers(self, response):
        """Add security headers to response"""
        # Security headers
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        
        # Content Security Policy (basic)
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.plot.ly; style-src 'self' 'unsafe-inline'"
        
        # Remove server information
        response.headers['Server'] = 'EcoTrack'
        
        return response

def create_app(config_name='default'):
    # Create Flask app with explicit template and static folders
    app = Flask(__name__, 
                template_folder='app/templates',
                static_folder='app/static')
    
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # Register custom template filters
    register_template_filters(app)
    
    # Add security headers middleware
    SecurityHeaders(app)
    
    # Initialize extensions
    db.init_app(app)
    
    # Login manager
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Please log in to access this page.'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    def allowed_file(filename):
        """Check if file extension is allowed"""
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in allowed_extensions
    
    # Basic Routes
    @app.route('/')
    def index():
        """Homepage route"""
        return render_template('index.html')
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        """User registration route"""
        if request.method == 'POST':
            try:
                # Check if user already exists
                existing_user = User.query.filter_by(email=request.form['email']).first()
                if existing_user:
                    flash('Email already registered. Please login.')
                    return redirect(url_for('login'))
                
                # Validate input
                username = request.form['username'].strip()
                email = request.form['email'].strip()
                password = request.form['password']
                
                if len(username) < 3:
                    flash('Username must be at least 3 characters long.')
                    return render_template('register.html')
                
                if len(password) < 6:
                    flash('Password must be at least 6 characters long.')
                    return render_template('register.html')
                
                # Create new user
                user = User(
                    username=username,
                    email=email
                )
                user.set_password(password)
                
                db.session.add(user)
                db.session.commit()
                
                flash('Registration successful! Please login.')
                return redirect(url_for('login'))
                
            except Exception as e:
                flash(f'Error during registration: {str(e)}')
                return render_template('register.html')
        
        return render_template('register.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """User login route"""
        if request.method == 'POST':
            try:
                user = User.query.filter_by(email=request.form['email']).first()
                
                if user and user.check_password(request.form['password']):
                    login_user(user)
                    flash('Login successful!')
                    next_page = request.args.get('next')
                    return redirect(next_page) if next_page else redirect(url_for('dashboard'))
                else:
                    flash('Invalid email or password.')
                    
            except Exception as e:
                flash(f'Login error: {str(e)}')
        
        return render_template('login.html')
    
    @app.route('/logout')
    @login_required
    def logout():
        """User logout route"""
        logout_user()
        flash('You have been logged out.')
        return redirect(url_for('index'))
    
    @app.route('/dashboard')
    @login_required
    @cached(timeout=300)  # NEW: Cache dashboard for 5 minutes
    def dashboard():
        """User dashboard route - Cached for performance"""
        # Get user's activities
        activities = UserActivity.query.filter_by(user_id=current_user.id).order_by(
            UserActivity.activity_date.desc()
        ).limit(10).all()
        
        # Calculate total footprint
        total_footprint = current_user.get_total_carbon_footprint()
        
        # Get receipt scan count
        receipt_scans = UserActivity.query.filter_by(
            user_id=current_user.id, 
            data_source='receipt_scan'
        ).count()
        
        # Calculate weekly footprint
        from datetime import timedelta
        week_ago = datetime.utcnow() - timedelta(days=7)
        weekly_activities = UserActivity.query.filter(
            UserActivity.user_id == current_user.id,
            UserActivity.activity_date >= week_ago
        ).all()
        
        weekly_footprint = sum(act.carbon_emission for act in weekly_activities)
        
        # Get ML recommendations if enough data
        ml_tips = []
        if len(activities) >= 3:
            try:
                recommender = MLRecommender(activities)
                ml_tips = recommender.generate_personalized_tips()
            except Exception as e:
                print(f"ML recommendation error: {e}")
                # Fallback to basic tips
                ml_tips = [{
                    'type': 'general',
                    'category': 'all',
                    'message': 'Continue tracking to get personalized AI recommendations!',
                    'impact': 'medium',
                    'confidence': 80
                }]
        
        return render_template('dashboard.html', 
                             activities=activities, 
                             total_footprint=total_footprint,
                             receipt_scans=receipt_scans,
                             weekly_footprint=weekly_footprint,
                             ml_tips=ml_tips)
    
    @app.route('/add-activity', methods=['POST'])
    @login_required
    def add_activity():
        """Add new activity route"""
        try:
            # Validate input
            carbon_emission = request.form.get('emission')
            description = request.form.get('description', '').strip()
            activity_type = request.form.get('type', 'general')
            
            if not carbon_emission or float(carbon_emission) < 0:
                flash('Please enter a valid emission value.')
                return redirect(url_for('dashboard'))
            
            if not description:
                flash('Please enter a description.')
                return redirect(url_for('dashboard'))
            
            activity = UserActivity(
                user_id=current_user.id,
                activity_type=activity_type,
                description=description,
                carbon_emission=float(carbon_emission),
                data_source='manual'
            )
            
            db.session.add(activity)
            db.session.commit()
            
            # NEW: Invalidate cache after adding activity
            cache.delete(f"dashboard:{current_user.id}")
            
            flash('Activity added successfully!')
            
        except ValueError:
            flash('Please enter a valid number for emissions.')
        except Exception as e:
            flash(f'Error adding activity: {str(e)}')
        
        return redirect(url_for('dashboard'))
    
    @app.route('/upload-receipt')
    @login_required
    def upload_receipt_page():
        """Receipt upload page"""
        return render_template('upload_receipt.html')
    
    @app.route('/analyze-receipt', methods=['POST'])
    @login_required
    def analyze_receipt():
        """API endpoint for receipt analysis"""
        try:
            if 'receipt_image' not in request.files:
                return jsonify({'success': False, 'error': 'No file uploaded'})
            
            file = request.files['receipt_image']
            if file.filename == '':
                return jsonify({'success': False, 'error': 'No file selected'})
            
            # Validate file type
            if not allowed_file(file.filename):
                return jsonify({'success': False, 'error': 'Invalid file type. Please upload an image (PNG, JPG, JPEG, GIF, WEBP).'})
            
            # Validate file size (10MB limit)
            if file.content_length > 10 * 1024 * 1024:
                return jsonify({'success': False, 'error': 'File size must be less than 10MB.'})
            
            # Save uploaded file
            filename = secure_filename(f"receipt_{current_user.id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Analyze receipt
            analyzer = ReceiptAnalyzer()
            result = analyzer.analyze_receipt(filepath)
            
            if result['success']:
                # Save activity to database
                activity = UserActivity(
                    user_id=current_user.id,
                    activity_type='shopping',
                    description=f"Receipt scan: ${result['analysis']['estimated_cost']:.2f} purchase",
                    carbon_emission=result['analysis']['total_emissions'],
                    data_source='receipt_scan'
                )
                db.session.add(activity)
                db.session.commit()
                
                # NEW: Invalidate cache after adding activity
                cache.delete(f"dashboard:{current_user.id}")
                
                # Clean up uploaded file
                try:
                    os.remove(filepath)
                except:
                    pass  # Ignore cleanup errors
                
                return jsonify(result)
            else:
                # Clean up file if analysis failed
                try:
                    os.remove(filepath)
                except:
                    pass
                return jsonify(result), 400
                
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    # Phase 3: Advanced Analytics Routes
    @app.route('/analytics')
    @login_required
    @cached(timeout=600)  # NEW: Cache analytics for 10 minutes
    def analytics_dashboard():
        """Advanced analytics dashboard - Cached for performance"""
        # Get user activities for analytics
        activities = UserActivity.query.filter_by(
            user_id=current_user.id
        ).order_by(UserActivity.activity_date.asc()).all()  # Order by date for proper trend analysis
        
        # Initialize analytics
        analytics = AdvancedAnalytics(activities)
        visualizer = DataVisualizer(activities)
        
        # Get various analyses
        trend_analysis = analytics.get_trend_analysis()
        category_breakdown = analytics.get_category_breakdown()
        peak_analysis = analytics.get_peak_analysis()
        recommendations = analytics.get_savings_recommendations()
        
        # Generate visualizations
        try:
            daily_trend_chart = visualizer.create_daily_trend_chart()
            category_chart = visualizer.create_category_pie_chart()
            weekly_pattern_chart = visualizer.create_weekly_pattern_chart()
            comparison_chart = visualizer.create_comparison_chart()
            source_chart = visualizer.create_source_breakdown_chart()
            # Ensure all chart JSON is valid and parseable
            import json as _json
            for chart_var in [daily_trend_chart, category_chart, weekly_pattern_chart, comparison_chart, source_chart]:
                if not chart_var or chart_var == '{}':
                    continue
                try:
                    _json.loads(chart_var)
                except Exception as e:
                    print(f"Chart JSON error: {e}")
        except Exception as e:
            print(f"Visualization error: {e}")
            daily_trend_chart = category_chart = weekly_pattern_chart = comparison_chart = source_chart = "{}"
            flash(f"Visualization error: Some charts may not display correctly.")
        
        # Get ML recommendations
        ml_tips = []
        if len(activities) >= 3:
            try:
                ml_recommender = MLRecommender(activities)
                ml_tips = ml_recommender.generate_personalized_tips()
            except Exception as e:
                print(f"ML recommendations error: {e}")
                ml_tips = [{
                    'type': 'general',
                    'category': 'all',
                    'message': 'Add more activities to get AI-powered recommendations!',
                    'impact': 'medium',
                    'confidence': 80
                }]
        
        # Try to get prediction if enough data
        prediction = {}
        if len(activities) >= 7:
            try:
                prediction = analytics.predict_future_emissions(days=30)
            except Exception as e:
                print(f"Prediction error: {e}")
                prediction = {'error': 'Prediction unavailable'}
        
        return render_template('analytics.html',
                            trend_analysis=trend_analysis,
                            category_breakdown=category_breakdown,
                            peak_analysis=peak_analysis,
                            recommendations=recommendations,
                            daily_trend_chart=daily_trend_chart,
                            category_chart=category_chart,
                            weekly_pattern_chart=weekly_pattern_chart,
                            comparison_chart=comparison_chart,
                            source_chart=source_chart,
                            ml_tips=ml_tips,
                            prediction=prediction,
                            activities_count=len(activities))
    
    # NEW: Phase 4 Performance Optimized API Endpoints
    @app.route('/api/analytics/trends')
    @login_required
    @cached(timeout=300)  # Cache trends for 5 minutes
    def api_analytics_trends():
        """API endpoint for trend data - Cached for performance"""
        activities = UserActivity.query.filter_by(
            user_id=current_user.id
        ).order_by(UserActivity.activity_date.asc()).all()
        
        analytics = AdvancedAnalytics(activities)
        
        return jsonify({
            'status': 'success',
            'data': {
                'trends': analytics.get_trend_analysis(),
                'categories': analytics.get_category_breakdown(),
                'peaks': analytics.get_peak_analysis(),
                'recommendations': analytics.get_savings_recommendations()
            }
        })
    
    @app.route('/api/analytics/predict')
    @login_required
    @cached(timeout=1800)  # Cache predictions for 30 minutes
    def api_analytics_predict():
        """API endpoint for emission predictions - Cached for performance"""
        activities = UserActivity.query.filter_by(
            user_id=current_user.id
        ).order_by(UserActivity.activity_date.asc()).all()
        
        analytics = AdvancedAnalytics(activities)
        prediction = analytics.predict_future_emissions(days=30)
        
        return jsonify({
            'status': 'success',
            'prediction': prediction
        })
    
    @app.route('/api/visualizations/<chart_type>')
    @login_required
    @cached(timeout=600)  # Cache visualizations for 10 minutes
    def api_visualizations(chart_type):
        """API endpoint for specific visualizations - Cached for performance"""
        activities = UserActivity.query.filter_by(
            user_id=current_user.id
        ).order_by(UserActivity.activity_date.asc()).all()
        
        visualizer = DataVisualizer(activities)
        
        chart_methods = {
            'daily_trend': visualizer.create_daily_trend_chart,
            'category_pie': visualizer.create_category_pie_chart,
            'weekly_pattern': visualizer.create_weekly_pattern_chart,
            'comparison': visualizer.create_comparison_chart,
            'source_breakdown': visualizer.create_source_breakdown_chart
        }
        
        if chart_type in chart_methods:
            try:
                chart_json = chart_methods[chart_type]()
                return jsonify({
                    'status': 'success',
                    'chart_type': chart_type,
                    'chart_data': json.loads(chart_json)
                })
            except Exception as e:
                return jsonify({
                    'status': 'error',
                    'message': f'Chart generation failed: {str(e)}'
                }), 500
        else:
            return jsonify({
                'status': 'error',
                'message': 'Invalid chart type'
            }), 400
    
    @app.route('/api/ml/recommendations')
    @login_required
    @cached(timeout=1800)  # Cache ML recommendations for 30 minutes
    def api_ml_recommendations():
        """API endpoint for ML recommendations - Cached for performance"""
        activities = UserActivity.query.filter_by(
            user_id=current_user.id
        ).all()
        
        try:
            recommender = MLRecommender(activities)
            recommendations = recommender.generate_personalized_tips()
            clusters = recommender.cluster_activities()
            
            return jsonify({
                'status': 'success',
                'recommendations': recommendations,
                'clusters': clusters
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'ML recommendations failed: {str(e)}'
            }), 500
    
    # NEW: Phase 4 Performance Monitoring Endpoints
    @app.route('/api/performance/metrics')
    @login_required
    def api_performance_metrics():
        """API endpoint for performance metrics"""
        # This would typically connect to a monitoring service
        # For now, we'll return basic cache statistics
        return jsonify({
            'status': 'success',
            'metrics': {
                'cache_enabled': True,
                'cache_type': 'SimpleCache (In-Memory)',
                'message': 'For production, configure Redis via REDIS_URL environment variable',
                'environment': config_name,
                'timestamp': datetime.utcnow().isoformat()
            }
        })
    
    @app.route('/api/cache/status')
    def api_cache_status():
        """Cache status endpoint"""
        return jsonify({
            'status': 'success',
            'cache': {
                'type': 'SimpleCache (In-Memory)',
                'enabled': True,
                'production_ready': False,  # SimpleCache is for development
                'message': 'For production deployment, set REDIS_URL environment variable to use Redis',
                'recommendation': 'Use Redis for production caching and scalability'
            }
        })
    
    @app.route('/api/cache/clear')
    @login_required
    def api_cache_clear():
        """Clear cache endpoint (admin function)"""
        try:
            cache.clear()
            return jsonify({
                'status': 'success',
                'message': 'Cache cleared successfully'
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': f'Cache clearance failed: {str(e)}'
            }), 500
    
    # Existing API endpoints with caching
    @app.route('/api/activities')
    @login_required
    @cached(timeout=300)  # Cache activities for 5 minutes
    def api_activities():
        """API endpoint to get user activities - Cached for performance"""
        try:
            activities = UserActivity.query.filter_by(user_id=current_user.id).order_by(
                UserActivity.activity_date.desc()
            ).all()
            
            activities_data = []
            for activity in activities:
                activities_data.append({
                    'id': activity.id,
                    'type': activity.activity_type,
                    'description': activity.description,
                    'emission': activity.carbon_emission,
                    'date': activity.activity_date.isoformat(),
                    'source': activity.data_source
                })
            
            return jsonify({
                'status': 'success',
                'data': activities_data,
                'total_emissions': current_user.get_total_carbon_footprint(),
                'activities_count': len(activities_data)
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/user/stats')
    @login_required
    @cached(timeout=300)  # Cache user stats for 5 minutes
    def api_user_stats():
        """API endpoint for user statistics - Cached for performance"""
        try:
            # Total activities
            total_activities = UserActivity.query.filter_by(user_id=current_user.id).count()
            
            # Receipt scans
            receipt_scans = UserActivity.query.filter_by(
                user_id=current_user.id, 
                data_source='receipt_scan'
            ).count()
            
            # Weekly footprint
            from datetime import timedelta
            week_ago = datetime.utcnow() - timedelta(days=7)
            weekly_activities = UserActivity.query.filter(
                UserActivity.user_id == current_user.id,
                UserActivity.activity_date >= week_ago
            ).all()
            weekly_footprint = sum(act.carbon_emission for act in weekly_activities)
            
            # Activity type distribution
            activity_types = db.session.query(
                UserActivity.activity_type,
                db.func.sum(UserActivity.carbon_emission)
            ).filter_by(user_id=current_user.id).group_by(UserActivity.activity_type).all()
            
            type_distribution = {
                activity_type: round(emission, 2) 
                for activity_type, emission in activity_types
            }
            
            return jsonify({
                'status': 'success',
                'data': {
                    'total_activities': total_activities,
                    'receipt_scans': receipt_scans,
                    'total_footprint': current_user.get_total_carbon_footprint(),
                    'weekly_footprint': round(weekly_footprint, 2),
                    'activity_distribution': type_distribution,
                    'member_since': current_user.created_at.isoformat()
                }
            })
            
        except Exception as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/test')
    @cached(timeout=3600)  # Cache API test for 1 hour
    def api_test():
        """Test API endpoint - Cached for performance"""
        return jsonify({
            'status': 'success',
            'message': 'EcoTrack API is working!',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '4.0.0',
            'features': [
                'authentication', 
                'activity_tracking', 
                'receipt_analysis', 
                'carbon_calculation',
                'advanced_analytics',
                'ml_recommendations',
                'data_visualization',
                'predictive_analytics',
                'caching_system',  # NEW: Phase 4 feature
                'performance_optimization',  # NEW: Phase 4 feature
                'security_headers'  # NEW: Phase 4 feature
            ],
            'environment': config_name
        })
    
    @app.route('/health')
    def health_check():
        """Enhanced health check endpoint"""
        try:
            # Test database connection
            db.session.execute('SELECT 1')
            db_status = 'healthy'
            
            # Test template rendering
            template_status = 'healthy'
            try:
                with app.app_context():
                    render_template('index.html')
            except Exception as e:
                template_status = f'unhealthy: {str(e)}'
            
            # Check upload folder
            upload_status = 'healthy' if os.path.exists(app.config['UPLOAD_FOLDER']) else 'unhealthy'
            
            # Check cache status
            cache_status = 'healthy'
            try:
                test_key = 'health_check'
                cache.set(test_key, 'test_value', 10)
                if cache.get(test_key) != 'test_value':
                    cache_status = 'unhealthy: cache test failed'
            except Exception as e:
                cache_status = f'unhealthy: {str(e)}'
            
            # Check ML dependencies
            ml_status = 'healthy'
            try:
                import sklearn
                import plotly
                import pandas
                import numpy
            except ImportError as e:
                ml_status = f'partial: {str(e)}'
            
            # Check template filters
            filter_status = 'healthy'
            try:
                test_dict = {'a': 1, 'b': 2}
                max_key = app.jinja_env.filters['max_key'](test_dict)
                if max_key != 'b':
                    filter_status = 'unhealthy: filter test failed'
            except Exception as e:
                filter_status = f'unhealthy: {str(e)}'
            
        except Exception as e:
            db_status = f'unhealthy: {str(e)}'
            template_status = 'unknown'
            upload_status = 'unknown'
            ml_status = 'unknown'
            filter_status = 'unknown'
            cache_status = 'unknown'
        
        return jsonify({
            'status': 'healthy',
            'services': {
                'database': db_status,
                'templates': template_status,
                'upload_folder': upload_status,
                'cache_system': cache_status,
                'ml_dependencies': ml_status,
                'template_filters': filter_status
            },
            'timestamp': datetime.utcnow().isoformat(),
            'environment': config_name,
            'phase': '4 - Production Ready',
            'version': '4.0.0',
            'security_headers': True
        })
    
    
    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('500.html'), 500
    
    @app.errorhandler(413)
    def too_large(error):
        return jsonify({'error': 'File too large. Maximum size is 10MB.'}), 413
    
    # NEW: Rate limiting for production
    @app.before_request
    def limit_remote_addr():
        """Simple rate limiting for production"""
        if app.config.get('ENV') == 'production':
            # Simple rate limiting logic would go here
            # For now, this is a placeholder for production rate limiting
            pass

    # Phase 5: Advanced Features
    @app.route('/advanced-dashboard')
    @login_required
    def advanced_dashboard():
        """Advanced dashboard with real-time features"""
        return render_template('advanced_dashboard.html')

    @app.route('/api/carbon-intensity/current')
    @login_required
    def api_carbon_intensity_current():
        """Get current carbon intensity data"""
        from app.services.carbon_intensity import carbon_intensity
        # Use user's country or default to US
        user_country = getattr(current_user, 'country', 'US')
        intensity_data = carbon_intensity.get_current_intensity(user_country) or {}
        optimal_times = carbon_intensity.get_optimal_charging_times(user_country) or []
        # Ensure intensity_data is a dict
        if not isinstance(intensity_data, dict):
            intensity_data = {}
        data = dict(intensity_data)
        data['optimal_times'] = optimal_times
        return jsonify({
            'status': 'success',
            'data': data
        })

    @app.route('/api/community/stats')
    @login_required
    def api_community_stats():
        """Get community statistics"""
        from app.services.community_features import CommunityFeatures
        community = CommunityFeatures()
        stats = community.get_community_stats()
        return jsonify({
            'status': 'success',
            'data': stats
        })

    @app.route('/api/community/leaderboard')
    @login_required
    def api_community_leaderboard():
        """Get community leaderboard"""
        from app.services.community_features import CommunityFeatures
        community = CommunityFeatures()
        leaderboard = community.get_leaderboard()
        return jsonify({
            'status': 'success',
            'data': leaderboard
        })

    @app.route('/api/behavioral/patterns')
    @login_required
    def api_behavioral_patterns():
        """Get user behavioral patterns"""
        activities = UserActivity.query.filter_by(user_id=current_user.id).all()
        from app.services.advanced_recommender import AdvancedRecommender
        recommender = AdvancedRecommender(activities)
        patterns = recommender.detect_behavioral_patterns()
        recommendations = recommender.generate_contextual_recommendations()
        return jsonify({
            'status': 'success',
            'data': {
                'patterns': patterns,
                'recommendations': recommendations
            }
        })

    @app.route('/api/challenges/join', methods=['POST'])
    @login_required
    def api_challenges_join():
        """Join a community challenge"""
        req_json = request.get_json(silent=True) or {}
        challenge_type = req_json.get('challenge_type')
        from app.services.community_features import CommunityFeatures
        community = CommunityFeatures()
        challenge = community.create_sustainability_challenge(challenge_type)
        return jsonify({
            'status': 'success',
            'challenge': challenge
        })

    @app.route('/api/impact/predict', methods=['POST'])
    @login_required
    def api_impact_predict():
        """Predict impact of behavioral changes"""
        req_json = request.get_json(silent=True) or {}
        change_type = req_json.get('change_type')
        change_magnitude = req_json.get('change_magnitude')
        activities = UserActivity.query.filter_by(user_id=current_user.id).all()
        from app.services.advanced_recommender import AdvancedRecommender
        recommender = AdvancedRecommender(activities)
        impact = recommender.predict_impact_of_change(change_type, change_magnitude)
        return jsonify({
            'status': 'success',
            'impact': impact
        })

    return app

if __name__ == '__main__':
    # Create application instance
    app = create_app()
    
    # Create database tables within application context
    with app.app_context():
        try:
            db.create_all()
            print("✅ Database tables created successfully!")
            
            # Check if upload folder exists
            if not os.path.exists(app.config['UPLOAD_FOLDER']):
                os.makedirs(app.config['UPLOAD_FOLDER'])
                print("✅ Upload folder created successfully!")
            
            # Check if we have any users
            user_count = User.query.count()
            print(f"👥 Users in database: {user_count}")
            if user_count == 0:
                print("💡 No users found. You can register a new account at /register")
            else:
                print("💡 Existing users can login at /login")
                
            # Check ML dependencies
            try:
                import sklearn
                import plotly
                import pandas
                import numpy
                print("✅ ML dependencies available")
            except ImportError as e:
                print("⚠️  Some ML features may be unavailable. Install: pip install scikit-learn plotly pandas numpy")
            
            # Check template filters
            try:
                test_dict = {'a': 1, 'b': 2}
                max_key = app.jinja_env.filters['max_key'](test_dict)
                if max_key == 'b':
                    print("✅ Template filters registered successfully")
                else:
                    print("⚠️  Template filters may not be working correctly")
            except Exception as e:
                print(f"⚠️  Template filter test failed: {e}")
            
            # Check cache system
            try:
                cache.set('startup_test', 'success', 10)
                if cache.get('startup_test') == 'success':
                    print("✅ Cache system initialized successfully")
                else:
                    print("⚠️  Cache system test failed")
            except Exception as e:
                print(f"⚠️  Cache system test failed: {e}")
                
        except Exception as e:
            print(f"❌ Database error: {e}")
            print("💡 Try deleting ecotrack.db file if it exists and restarting")
    
    # Development server configuration
    print("\n" + "="*70)
    print("🚀 EcoTrack Development Server Starting...")
    print("="*70)
    print("📊 Homepage: http://127.0.0.1:5000")
    print("🔧 Health Check: http://127.0.0.1:5000/health")
    print("🧪 API Test: http://127.0.0.1:5000/api/test")
    print("💾 Cache Status: http://127.0.0.1:5000/api/cache/status")
    print("📈 Performance: http://127.0.0.1:5000/api/performance/metrics")
    print("👤 Register: http://127.0.0.1:5000/register")
    print("🔐 Login: http://127.0.0.1:5000/login")
    print("📄 Receipt Scan: http://127.0.0.1:5000/upload-receipt")
    print("📈 Dashboard: http://127.0.0.1:5000/dashboard")
    print("📊 Analytics: http://127.0.0.1:5000/analytics")
    print("="*70)
    print("🎯 PHASE 4 FEATURES:")
    print("   • Production-Ready Configuration")
    print("   • Performance Caching System")
    print("   • Security Headers")
    print("   • Enhanced Health Monitoring")
    print("   • Docker & Deployment Ready")
    print("   • Rate Limiting Foundation")
    print("="*70)
    print("⏹️  Press Ctrl+C to stop the server")
    print("="*70 + "\n")
    
    # Run the application
    app.run(
        debug=True, 
        host='0.0.0.0', 
        port=5000,
        use_reloader=True
    )