# GR1D - The Blue Grid

A fully functional Pinterest-like website built with Python (Flask), featuring a distinct "Blue Grid" aesthetic.

## Features

- **User Authentication:** Sign up, login, and logout.
- **Design:**
    - **Visual Theme:** White background with a prominent Blue Grid pattern.
    - **Top Navigation:** Fixed header with "GR1D" title on the left (links to home) and nav links on the right.
    - **Creation Action:** A Floating Action Button (FAB) "+" centered at the bottom.
    - **Masonry Layout:** Responsive grid (2 columns on mobile) displaying original media aspect ratios.
    - **Detail View:** Side-by-side layout for viewing posts (Media Left / Info Right).
    - **Typography:** 'Space Grotesk' for a modern, technical feel.
- **Uploads:** Upload images and videos with automatic compression (images resized to 1920px, videos re-encoded).
- **Profiles:** User profiles displaying their collections.

## Setup Instructions

1. **Install Dependencies:**
   Ensure you have Python installed, then run:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application:**
   ```bash
   python app.py
   ```

3. **Access the Website:**
   Open your browser and navigate to: `http://127.0.0.1:5000`

## Deployment & Hosting

To host this website online, you can use one of the following cloud platforms:

### Recommended Hosting Providers

*   **[Render](https://render.com/):** Easy to setup, offers a free tier for web services.
*   **[Heroku](https://www.heroku.com/):** Popular choice, though the free tier is gone. Great documentation.
*   **[Railway](https://railway.app/):** Very developer-friendly, good for simple deployments.
*   **[PythonAnywhere](https://www.pythonanywhere.com/):** Specifically designed for Python apps, easy to use.

### Important Note on File Uploads (Persistence)

**Will uploaded images and videos work normally when deployed?**

If you deploy to standard "Serverless" or "Container-based" platforms like **Heroku** or **Render (Web Service)** using their basic/free tiers, **uploaded files will not persist permanently.**

*   **Why?** These platforms use "ephemeral filesystems". This means every time you deploy new code, or the server restarts (which happens daily or when idle), any files uploaded to the `static/uploads` folder will be **deleted**.
*   **The Solution:** For a production application where user uploads need to last forever, you should configure your app to upload files to a cloud storage service like **AWS S3**, **Google Cloud Storage**, or **Cloudinary**, instead of saving them to the local disk.
*   **Alternative:** Use a hosting provider that offers "Persistent Disk" (like Render Disk or Railway Volumes), or use a VPS (like DigitalOcean Droplet) where you have full control over the filesystem.

## Project Structure

- `app.py`: Main application file containing routes and configuration.
- `models.py`: Database models (User, Post).
- `utils.py`: Helper functions for media compression.
- `templates/`: HTML templates.
- `static/`: CSS styles and uploaded files.

## Note

The application uses a local SQLite database (`pinterest_clone.db`). Like the file uploads, this database file will reset on ephemeral file systems. For production, switch to **PostgreSQL**.
