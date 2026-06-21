# CarbonTrace - Carbon Footprint Tracking Platform

A full-stack web application that helps individuals understand, track, and reduce their carbon footprint through activity tracking, personalized insights, and gamification.

## Features

- **Carbon Footprint Calculator**: Automatically calculate CO2 emissions from transport, food, and energy activities
- **Activity Tracking**: Log daily activities with detailed categorization
- **Analytics Dashboard**: Visualize your emissions with charts and trends
- **Personalized Recommendations**: AI-based suggestions to reduce your carbon footprint
- **Gamification**: Earn points, maintain streaks, and collect badges

## Tech Stack

### Frontend
- Next.js 14 (App Router)
- Tailwind CSS
- Recharts for data visualization
- TypeScript

### Backend
- FastAPI (Python)
- SQLAlchemy ORM
- PostgreSQL
- Redis (caching)
- JWT authentication

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Node.js 20+ (for local development)
- Python 3.11+ (for local development)
- PostgreSQL 15+
- Redis 7+

### Quick Start with Docker

```bash
# Clone the repository
git clone <repository-url>
cd carbon-trace

# Start all services
docker-compose up -d

# The application will be available at:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

### Local Development

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your database credentials

# Run the development server
uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run the development server
npm run dev
```

## Project Structure

```
carbon-trace/
├── backend/
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── core/          # Configuration and security
│   │   ├── models/        # Database models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   └── main.py        # FastAPI application
│   ├── tests/             # Unit tests
│   └── requirements.txt
├── frontend/
│   ├── app/               # Next.js pages
│   ├── components/        # React components
│   ├── lib/               # Utilities and API
│   └── package.json
├── docker/
│   └── docker-compose.yml
└── SPEC.md                # Detailed specifications
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh JWT token
- `GET /api/auth/me` - Get current user

### Activities
- `POST /api/activities` - Log new activity
- `GET /api/activities` - Get activity history
- `DELETE /api/activities/{id}` - Delete activity

### Emissions
- `GET /api/emissions/summary` - Get emission summary
- `GET /api/emissions/trends` - Get emission trends
- `GET /api/emissions/breakdown` - Get emission breakdown

### Recommendations
- `GET /api/recommendations` - Get personalized recommendations

### Gamification
- `GET /api/gamification/stats` - Get user stats
- `POST /api/gamification/check-in` - Daily check-in

## Carbon Emission Factors

### Transport (kg CO2 per km)
| Mode | Factor |
|------|--------|
| Car (petrol) | 0.21 |
| Car (diesel) | 0.17 |
| Car (electric) | 0.05 |
| Bus | 0.089 |
| Train | 0.041 |

### Food (kg CO2 per day)
| Type | Factor |
|------|--------|
| Vegan | 2.0 |
| Vegetarian | 3.0 |
| Omnivore | 7.0 |

### Energy (kg CO2 per kWh)
| Source | Factor |
|--------|--------|
| Grid electricity | 0.42 |
| Natural gas | 0.20 |
| Renewable | 0.00 |

## Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## License

MIT License
