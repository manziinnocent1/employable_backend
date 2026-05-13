# Employable Backend API Documentation

A professional, innovative job matching platform backend built with Django and Django REST Framework.

## Features

### 👥 Role-Based Access
- **Jobseeker**: Browse jobs, apply, manage profile & skills, messaging
- **Employer**: Post jobs, manage applications, ATS, analytics
- **Admin**: User management, moderation, system dashboard

### 🎯 Core Features
- **Job Postings**: Full job management with search, filtering, trending jobs
- **Applications**: Track applications with status workflow (applied → offered → accepted)
- **Profiles**: Rich jobseeker profiles with skills, experience, education
- **Messaging**: Direct messaging between jobseekers and employers
- **Notifications**: Real-time alerts for applications, messages, status changes
- **Reviews & Ratings**: Employer and jobseeker ratings system
- **Admin Dashboard**: Audit logs, user verification, moderation tools

## Technology Stack
- Django 4.2.30
- Django REST Framework 3.16.1
- JWT Authentication (djangorestframework-simplejwt)
- CORS Headers
- SQLite (development), PostgreSQL (recommended production)

## Project Structure

```
backend/
├── accounts/              # User authentication & management
│   ├── models.py         # User model with role-based access
│   ├── views.py          # Authentication endpoints
│   ├── serializers.py    # User serializers
│   └── urls.py           # Auth routes
├── core/                 # Main application
│   ├── models.py         # All business models
│   ├── views.py          # API viewsets
│   ├── serializers.py    # DRF serializers
│   ├── permissions.py    # Custom permissions
│   └── urls.py           # API routes
├── employable/           # Project settings
│   ├── settings.py       # Django configuration
│   ├── urls.py           # Main URL routing
│   └── wsgi.py          # WSGI application
└── manage.py            # Django management script
```

## Installation & Setup

### 1. Activate Virtual Environment
```bash
source backend/env/bin/activate
```

### 2. Install Dependencies (Already Done)
```bash
pip install djangorestframework djangorestframework-simplejwt Pillow django-cors-headers
```

### 3. Create Superuser
```bash
python manage.py createsuperuser
```

### 4. Run Development Server
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/v1/`

## API Endpoints

### Authentication
- `POST /api/v1/auth/token/` - Get access and refresh tokens
- `POST /api/v1/auth/token/refresh/` - Refresh access token
- `POST /api/v1/auth/users/register/` - Register new user
- `GET /api/v1/auth/users/me/` - Get current user profile
- `POST /api/v1/auth/users/change_password/` - Change password

### Companies (Employers)
- `GET /api/v1/companies/` - List all companies
- `POST /api/v1/companies/` - Create company profile
- `GET /api/v1/companies/{id}/` - Get company details
- `PUT /api/v1/companies/{id}/` - Update company
- `DELETE /api/v1/companies/{id}/` - Delete company
- `GET /api/v1/companies/{id}/job_postings/` - Get company's job postings
- `GET /api/v1/companies/{id}/statistics/` - Get company statistics

### Job Postings
- `GET /api/v1/job-postings/` - List all active jobs
- `POST /api/v1/job-postings/` - Create job posting (employer only)
- `GET /api/v1/job-postings/{id}/` - Get job details
- `PUT /api/v1/job-postings/{id}/` - Update job
- `DELETE /api/v1/job-postings/{id}/` - Delete job
- `GET /api/v1/job-postings/trending/` - Get trending jobs
- `GET /api/v1/job-postings/by_location/?location=New York` - Filter by location
- `GET /api/v1/job-postings/by_remote_work/?remote_work=remote` - Filter by remote work
- `POST /api/v1/job-postings/{id}/view_increment/` - Increment view count
- `GET /api/v1/job-postings/{id}/applications/` - Get applications for a job

### Jobseeker Profiles
- `GET /api/v1/jobseeker-profiles/` - List all jobseeker profiles
- `POST /api/v1/jobseeker-profiles/` - Create profile (jobseeker only)
- `GET /api/v1/jobseeker-profiles/{id}/` - Get profile details
- `PUT /api/v1/jobseeker-profiles/{id}/` - Update profile
- `GET /api/v1/jobseeker-profiles/{id}/applications/` - Get jobseeker's applications
- `POST /api/v1/jobseeker-profiles/{id}/endorse_skill/` - Endorse a skill

### Skills
- `GET /api/v1/skills/` - List all skills
- `GET /api/v1/skills/?search=Python` - Search skills

### Applications
- `GET /api/v1/applications/` - List applications (filtered by role)
- `POST /api/v1/applications/` - Apply for a job
- `GET /api/v1/applications/{id}/` - Get application details
- `PATCH /api/v1/applications/{id}/update_status/` - Update application status
- `POST /api/v1/applications/{id}/rate_application/` - Rate an application
- `GET /api/v1/applications/statistics/` - Get application statistics

### Messages
- `GET /api/v1/messages/` - List all messages
- `POST /api/v1/messages/` - Send message
- `GET /api/v1/messages/unread/` - Get unread messages
- `POST /api/v1/messages/{id}/mark_as_read/` - Mark as read
- `GET /api/v1/messages/conversation/?user_id=2` - Get conversation with user

### Notifications
- `GET /api/v1/notifications/` - List notifications
- `POST /api/v1/notifications/{id}/mark_as_read/` - Mark as read
- `POST /api/v1/notifications/mark_all_as_read/` - Mark all as read
- `GET /api/v1/notifications/unread_count/` - Get unread count

### Reviews & Ratings
- `GET /api/v1/reviews/` - List reviews
- `POST /api/v1/reviews/` - Create review
- `GET /api/v1/reviews/user_reviews/?user_id=2` - Get reviews for user
- `GET /api/v1/reviews/user_rating/?user_id=2` - Get average rating

### Admin Tools
- `GET /api/v1/admin-logs/` - List admin activity logs (admin only)
- `GET /api/v1/admin-logs/admin_actions/?admin_id=1` - Get admin's actions
- `GET /api/v1/admin-logs/recent_actions/?limit=10` - Get recent admin actions
- `POST /api/v1/auth/users/{id}/verify_user/` - Verify user (admin only)
- `POST /api/v1/auth/users/{id}/suspend_user/` - Suspend user (admin only)

## Authentication

All protected endpoints require JWT authentication. Include the token in the Authorization header:

```bash
Authorization: Bearer <your_access_token>
```

### Example Login Flow

1. **Register a new user:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/users/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepass123",
    "first_name": "John",
    "last_name": "Doe",
    "role": "jobseeker"
  }'
```

2. **Get tokens:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "securepass123"
  }'
```

3. **Use the access token:**
```bash
curl -X GET http://localhost:8000/api/v1/jobseeker-profiles/ \
  -H "Authorization: Bearer <access_token>"
```

## Models Overview

### User Model
- `username`, `email`, `password`
- `first_name`, `last_name`, `phone_number`
- `role` (choices: jobseeker, employer, admin)

### JobSeekerProfile
- One-to-One with User
- `resume`, `bio`, `profile_picture`
- `job_title`, `experience_level`
- `expected_salary_min/max`, `availability`
- Relations: skills, experiences, education, applications

### Company
- One-to-One with User (employer)
- `name`, `description`, `industry`, `website`
- `location`, `logo`, `is_verified`

### JobPosting
- Foreign Key to Company
- `title`, `description`, `requirements`, `benefits`
- `salary_min/max`, `job_type`, `remote_work`
- `status` (draft, active, closed, expired)
- `deadline`, `views_count`, `applications_count`

### Application
- Foreign Keys to JobSeekerProfile and JobPosting
- `status` (applied, viewed, shortlisted, rejected, offered, accepted, declined)
- `cover_letter`, `rating`, `notes`
- `applied_at`, `viewed_at`

### Message & Notification
- Real-time communication between users
- Notification types: application, message, status_change, job_match, profile

### Review
- Ratings and feedback from users about employers and jobseekers
- `rating` (1-5 scale)
- `review_type` (employer, jobseeker)

## Permission Classes

- `IsJobseeker` - Only jobseekers
- `IsEmployer` - Only employers
- `IsAdmin` - Only admins
- `IsJobseekerOrReadOnly` - Jobseekers can edit own profile, others read
- `IsEmployerOrReadOnly` - Employers can edit own postings, others read
- `IsOwnUserOrAdmin` - Users can edit own data or admins can edit anyone's
- `IsOwnerOrReadOnly` - Owners can edit, everyone else can read

## Filtering & Search

### Search Examples
```bash
# Search jobs by title or company
GET /api/v1/job-postings/?search=Python Developer

# Search jobseekers by name
GET /api/v1/jobseeker-profiles/?search=John Doe

# Search companies
GET /api/v1/companies/?search=Google
```

### Ordering Examples
```bash
# Order jobs by newest first
GET /api/v1/job-postings/?ordering=-created_at

# Order by salary (highest first)
GET /api/v1/job-postings/?ordering=-salary_max
```

### Pagination
```bash
# Get page 2 with 20 items per page
GET /api/v1/job-postings/?page=2&page_size=20
```

## Error Handling

Standard HTTP status codes are used:
- `200 OK` - Successful request
- `201 Created` - Resource created
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Missing/invalid authentication
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `500 Server Error` - Internal server error

## Rate Limiting

- Anonymous users: 100 requests/hour
- Authenticated users: 1000 requests/hour

## Development Features

- **Admin Panel**: Fully configured at `/admin/` with all models
- **Auto-generated API Documentation**: Available via Django REST Framework
- **CORS Enabled**: For frontend development
- **Pagination**: Default 10 items per page, adjustable
- **Filtering & Searching**: Built-in for most endpoints

## Next Steps

1. **Set up PostgreSQL** for production
2. **Configure environment variables** (.env file)
3. **Add email notifications** (email backend)
4. **Implement file storage** (AWS S3 for media)
5. **Set up CI/CD** (GitHub Actions)
6. **Add API tests** (pytest)
7. **Configure logging**
8. **Security hardening** (production settings)

## Admin Panel

Access the Django admin panel at: `http://localhost:8000/admin/`

All models are fully registered and accessible:
- User Management
- Company Profiles
- Job Postings
- Applications
- Messages & Notifications
- Reviews
- Admin Audit Logs

## Support & Documentation

For more information about Django REST Framework, visit:
- https://www.django-rest-framework.org/
- https://django.readthedocs.io/

For JWT authentication details:
- https://django-rest-framework-simplejwt.readthedocs.io/
