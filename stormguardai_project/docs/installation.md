# Installation Steps

1. Install Python 3.10+.
2. Create virtual environment.
3. Install dependencies from `requirements.txt`.
4. Create MySQL database using `database/schema.sql`.
5. Copy `.env.example` to `.env`.
6. Add your OpenWeather API key.
7. Run:
   ```bash
   python run.py
   ```

## Sample .env
```env
SECRET_KEY=change-this-secret
DATABASE_URL=mysql://root:password@localhost/stormguardai
OPENWEATHER_API_KEY=your_key
```
