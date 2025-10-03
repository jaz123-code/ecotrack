# EcoTrack - Your Personal Carbon Footprint Tracker

EcoTrack is a user-friendly mobile application designed to help individuals monitor and reduce their carbon footprint. By tracking daily activities and providing actionable insights, EcoTrack empowers users to make more sustainable choices and contribute to a healthier planet.

## Features

*   **Activity Tracking:** Easily log daily activities such as transportation, energy consumption, and diet to calculate your carbon emissions.
*   **Carbon Footprint Dashboard:** Visualize your carbon footprint over time with intuitive graphs and statistics.
*   **Personalized Recommendations:** Receive tailored suggestions and tips to reduce your environmental impact.
*   **Goal Setting:** Set personal carbon reduction goals and track your progress.
*   **Educational Resources:** Access a library of articles and resources to learn more about sustainability and climate change.
*   **Community & Challenges (Coming Soon):** Connect with friends, participate in challenges, and share your eco-friendly journey.

## Technologies Used

*   **Frontend:** React Native (for cross-platform mobile development)
*   **Backend:** Node.js with Express.js
*   **Database:** MongoDB
*   **Authentication:** JWT (JSON Web Tokens)
*   **Deployment:** Heroku (for backend), Google Play Store/Apple App Store (for mobile app)

## Getting Started

### Prerequisites

Before you begin, ensure you have the following installed:

*   Node.js (LTS version recommended)
*   npm or yarn
*   React Native CLI or Expo CLI
*   MongoDB (local or cloud-based)

### Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/your-username/EcoTrack.git
    cd EcoTrack
    ```

2.  **Install backend dependencies:**

    ```bash
    cd backend
    npm install
    # or yarn install
    ```

3.  **Install frontend dependencies:**

    ```bash
    cd ../frontend
    npm install
    # or yarn install
    ```

### Configuration

1.  **Backend Environment Variables:**
    Create a `.env` file in the `backend` directory and add the following:

    ```
    PORT=5000
    MONGO_URI=your_mongodb_connection_string
    JWT_SECRET=your_jwt_secret_key
    # ecotrack
