# CarbonTrace - Carbon Footprint Tracking Platform

## 1. Overview

**Product Name:** CarbonTrace  
**Type:** Full-stack Web Application  
**Core Functionality:** Help individuals understand, track, and reduce their carbon footprint through activity tracking, personalized insights, and gamification.  
**Target Users:** Environmentally conscious individuals seeking to monitor and reduce their carbon emissions.

---

## 2. Tech Stack

### Frontend
- **Framework:** Next.js 14 (App Router)
- **Styling:** Tailwind CSS
- **Charts:** Recharts
- **State Management:** React Context + Hooks
- **HTTP Client:** Axios

### Backend
- **Framework:** FastAPI (Python 3.11+)
- **Auth:** JWT (python-jose)
- **Password Hashing:** bcrypt (passlib)
- **Database ORM:** SQLAlchemy
- **Migration:** Alembic
- **Validation:** Pydantic

### Database
- **Primary:** PostgreSQL 15
- **Cache:** Redis

### DevOps
- **Containerization:** Docker & Docker Compose
- **CI/CD:** GitHub Actions

---

## 3. System Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Frontend  │────▶│  API Gateway│────▶│   Backend   │
│  (Next.js)  │     │   (Nginx)   │     │  (FastAPI)  │
└─────────────┘     └─────────────┘     └─────────────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────┐
                    │                          │                          │
              ┌─────▼─────┐            ┌───────▼───────┐          ┌───────▼───────┐
              │    Auth   │            │   Carbon      │          │   User       │
              │  Service  │            │  Calculation  │          │   Profile    │
              └───────────┘            │   Service     │          │   Service    │
                                       └───────────────┘          └───────────────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────┐
                    │                          │                          │
              ┌─────▼─────┐            ┌───────▼───────┐          ┌───────▼───────┐
              │ PostgreSQL│            │     Redis     │          │  AI Rec      │
              │  Database │            │    Cache      │          │   Engine     │
              └───────────┘            └───────────────┘          └───────────────┘
```

---

## 4. Database Schema

### Users Table
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| name | VARCHAR(100) | NOT NULL |
| email | VARCHAR(255) | UNIQUE, NOT NULL |
| password_hash | VARCHAR(255) | NOT NULL |
| created_at | TIMESTAMP | DEFAULT NOW() |
| updated_at | TIMESTAMP | DEFAULT NOW() |

### Activities Table
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| user_id | UUID | FK → Users.id |
| type | ENUM | 'transport', 'food', 'energy' |
| subtype | VARCHAR(50) | e.g., 'car', 'train', 'beef' |
| value | DECIMAL(10,2) | NOT NULL |
| unit | VARCHAR(20) | e.g., 'km', 'kg', 'kWh' |
| carbon_emission | DECIMAL(10,4) | NOT NULL |
| created_at | TIMESTAMP | DEFAULT NOW() |

### Emissions Summary Table
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| user_id | UUID | FK → Users.id |
| total_emission | DECIMAL(12,4) | DEFAULT 0 |
| weekly_emission | DECIMAL(12,4) | DEFAULT 0 |
| monthly_emission | DECIMAL(12,4) | DEFAULT 0 |
| transport_emission | DECIMAL(12,4) | DEFAULT 0 |
| food_emission | DECIMAL(12,4) | DEFAULT 0 |
| energy_emission | DECIMAL(12,4) | DEFAULT 0 |
| updated_at | TIMESTAMP | DEFAULT NOW() |

### User Stats Table (Gamification)
| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PRIMARY KEY |
| user_id | UUID | FK → Users.id, UNIQUE |
| points | INTEGER | DEFAULT 0 |
| streak_days | INTEGER | DEFAULT 0 |
| longest_streak | INTEGER | DEFAULT 0 |
| badges | JSONB | DEFAULT '[]' |
| created_at | TIMESTAMP | DEFAULT NOW() |

---

## 5. Carbon Calculation Logic

### Transport Emissions (kg CO₂)
| Mode | Factor |
|------|--------|
| Car (petrol) | 0.21 kg/km |
| Car (diesel) | 0.17 kg/km |
| Car (electric) | 0.05 kg/km |
| Motorcycle | 0.10 kg/km |
| Bus | 0.089 kg/km |
| Train | 0.041 kg/km |
| Flight (short-haul) | 0.15 kg/km |
| Flight (long-haul) | 0.10 kg/km |

### Food Emissions (kg CO₂ per day)
| Type | Factor |
|------|--------|
| Vegan | 2.0 kg/day |
| Vegetarian | 3.0 kg/day |
| Pescatarian | 4.0 kg/day |
| Omnivore (meat-heavy) | 7.0 kg/day |

### Energy Emissions (kg CO₂ per kWh)
| Source | Factor |
|--------|--------|
| Grid electricity | 0.42 kg/kWh |
| Natural gas | 0.20 kg/kWh |
| Renewable | 0.00 kg/kWh |

---

## 6. API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login (returns JWT)
- `POST /api/auth/refresh` - Refresh JWT token
- `GET /api/auth/me` - Get current user

### User Profile
- `GET /api/user/profile` - Get user profile
- `PUT /api/user/profile` - Update user profile

### Activities
- `POST /api/activities` - Log new activity
- `GET /api/activities` - Get activity history (with pagination)
- `GET /api/activities/{id}` - Get single activity
- `DELETE /api/activities/{id}` - Delete activity

### Emissions
- `GET /api/emissions/summary` - Get emission summary
- `GET /api/emissions/trends` - Get weekly/monthly trends
- `GET /api/emissions/breakdown` - Get breakdown by category

### Recommendations
- `GET /api/recommendations` - Get personalized recommendations
- `GET /api/recommendations/achievements` - Get achieved badges

### Gamification
- `GET /api/gamification/stats` - Get user stats (points, streak)
- `GET /api/gamification/badges` - Get all available badges
- `POST /api/gamification/check-in` - Daily check-in

---

## 7. Frontend Pages

### Public Pages
- `/` - Landing page with hero and features
- `/login` - Login page
- `/register` - Registration page

### Protected Pages (require auth)
- `/dashboard` - Main dashboard with emission summary
- `/track` - Activity logging page
- `/history` - Activity history with filters
- `/analytics` - Detailed charts and trends
- `/recommendations` - AI recommendations page
- `/profile` - User profile settings

---

## 8. Gamification System

### Points System
- Log activity: +10 points
- Daily check-in: +5 points
- Reach daily goal: +20 points
- Complete recommendation: +50 points

### Badges
| Badge | Criteria |
|-------|----------|
| First Step | Log first activity |
| Week Warrior | 7-day streak |
| Month Master | 30-day streak |
| Green Traveler | 100km by public transport |
| Plant Powered | 7 days vegetarian |
| Energy Saver | Reduce energy by 20% |

### Streaks
- Consecutive days of logging at least one activity
- Streak freezes (1 per week) available

---

## 9. Security Requirements

- JWT tokens with 30-min expiry (access) + 7-day expiry (refresh)
- Passwords hashed with bcrypt (12 rounds)
- HTTPS only in production
- Rate limiting: 100 requests/minute
- Input validation on all endpoints
- CORS configured for frontend origin

---

## 10. Project Structure

```
/carbon-trace
├── /frontend                 # Next.js application
│   ├── /app
│   │   ├── /(public)        # Public routes
│   │   ├── /(protected)    # Protected routes
│   │   └── /api             # API routes
│   ├── /components
│   ├── /lib
│   └── /styles
├── /backend                  # FastAPI application
│   ├── /app
│   │   ├── /api            # API routes
│   │   ├── /core           # Config, security
│   │   ├── /models         # SQLAlchemy models
│   │   ├── /schemas        # Pydantic schemas
│   │   ├── /services       # Business logic
│   │   └── /main.py
│   ├── /tests
│   └── requirements.txt
├── /docker
│   ├── docker-compose.yml
│   └── Dockerfile
└── README.md
```

---

## 11. Environment Variables

### Backend (.env)
```
DATABASE_URL=postgresql://user:password@localhost:5432/carbontrace
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```
