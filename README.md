# Healthcare Backend MVP

A RESTful healthcare backend built with Django, Django REST Framework, `djangorestframework-simplejwt`, and Neon PostgreSQL.

## Setup Steps

1. Create and activate a Python 3.15 virtual environment:
   ```powershell
   py -3.15 -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your `SECRET_KEY`, `DEBUG`, and Neon PostgreSQL credentials (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`).
4. Run migrations:
   ```powershell
   python manage.py migrate
   ```
5. Start the development server:
   ```powershell
   python manage.py runserver
   ```

## API Endpoints

### Authentication
- `POST /api/auth/register/` — Register a user (`name`, `email`, `password`).
- `POST /api/auth/login/` — Log in with `email` and `password` to get `access` and `refresh` JWT tokens.

### Patients (JWT required; scoped to creator)
- `GET /api/patients/` — List patients created by the logged-in user.
- `POST /api/patients/` — Create a patient (`name`, `age`, `gender`, `phone`, `address`).
- `GET /api/patients/<id>/` — Get a patient by ID (`404` if owned by another user).
- `PUT /api/patients/<id>/` — Update a patient (`404` if owned by another user).
- `DELETE /api/patients/<id>/` — Delete a patient (`404` if owned by another user).

### Doctors (JWT required; readable by all, editable/deletable by creator)
- `GET /api/doctors/` — List all doctors.
- `POST /api/doctors/` — Create a doctor (`name`, `specialization`, `email`, `phone`, `experience_years`).
- `GET /api/doctors/<id>/` — Get a doctor by ID.
- `PUT /api/doctors/<id>/` — Update a doctor (`403` if not the creator).
- `DELETE /api/doctors/<id>/` — Delete a doctor (`403` if not the creator).

### Patient-Doctor Mappings (JWT required; scoped to user's own patients)
- `GET /api/mappings/` — List mappings for the logged-in user's patients.
- `POST /api/mappings/` — Assign a doctor to a patient (`patient`, `doctor`).
- `GET /api/mappings/<id>/` — Treat `id` as `patient_id` and return all doctors assigned to that patient (`404` if owned by another user).
- `DELETE /api/mappings/<id>/` — Treat `id` as `mapping_id` and delete that mapping (`404` if the patient belongs to another user).

## Design Choices Where Assignment Was Unclear

- **User model & email login**: Used Django's built-in `User` model (`email` stored normalized to lowercase in both `username` and `email`, `name` stored in `first_name`) with case-insensitive duplicate checks on registration and email-based authentication on login.
- **Ownership & access rules**:
  - Patients belong strictly to `created_by` (non-owners receive `404` on detail routes and cannot see them in lists).
  - Doctors can be read by any authenticated user, while `PUT`/`DELETE` require the creator (`403` otherwise).
  - Mappings are restricted to the user's own patients (`403` if attempting to map another user's patient, `404` on `/api/mappings/<id>/` for another user's patient or mapping).
- **`/api/mappings/<id>/` dual semantics**: Handled in a single `APIView` (`MappingDetailView`) where `GET` returns serialized `Doctor` objects for `patient_id` and `DELETE` removes the mapping by `mapping_id` (`204 No Content`).
- **Validation & tokens**: Enforced `age` between `0` and `120`, non-negative `experience_years`, unique case-insensitive doctor `email`, unique `(patient, doctor)` mapping pairs, and a 60-minute JWT `access` token lifetime.
