# Django Task Management API

A Django REST Framework API for managing different types of tasks (installation, maintenance, quality check, logistic, and audit) with optimized database queries and comprehensive filtering capabilities.

## Getting Started

### Prerequisites

- Django >= 4.0
- PostgreSQL database
- Virtual environment (venv)

### Installation

1. **Create and activate a virtual environment:**

```bash
python3 -m venv venv
source venv/bin/activate 
```

2. **Install dependencies:**

```bash
pip install -r requirements.txt
```

### Database Setup

1. **Create a PostgreSQL database** for the project.

2. **Create a `.env` file** in the project root with the following environment variables:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
```

3. **Run migrations:**

```bash
python manage.py migrate
```

4. **Seed the database with test data:**

```bash
python manage.py seed
```

This command will create:
- 1,000 Products
- 1,000 Houses
- 1,000 Foundations
- 20,000 Tasks (4,000 of each type)

5. **Start the development server:**

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/tasks/`

## Running Tests

Run the test suite using Django's test runner:

```bash
python manage.py test djangoTask.test_api
```

The test suite includes 15 comprehensive tests covering:
- List and detail views
- Filtering by type, product reference, house, and foundation
- Ordering by various date fields
- Pagination
- Serializer field validation
- Key date property calculation

## API Endpoints

### List Tasks
```
GET /api/tasks/
```

**Query Parameters:**
- `type`: Filter by task type (exact match)
  - Values: `installation`, `maintenance`, `quality_check`, `logistic`, `audit`
- `product__reference`: Filter by product reference (exact match)
- `house`: Filter by house ID (exact match)
- `foundation`: Filter by foundation ID (exact match)
- `ordering`: Order results by field
  - Values: `created_at`, `scheduled_date`, `planned_shipping_date`
  - Prefix with `-` for descending order (e.g., `-created_at`)
- `page`: Page number for pagination
- `page_size`: Number of results per page (max 100, default 25)

**Example:**
```
GET /api/tasks/?type=installation&ordering=-created_at&page=1
```

### Task Detail
```
GET /api/tasks/{id}/
```

## Architecture Decision: Single Table with Type Field

### Design Choice

I went with a single `Task` table that has a `type` field to handle all five task types (installation, maintenance, quality_check, logistic, audit). I considered using separate tables for each type or Django's polymorphic inheritance, but decided against it.

### Why This Approach

The main reason is performance. Having everything in one table means no JOINs when querying across different task types, which makes queries faster. Bulk operations like inserts and updates are also more efficient since you're working with a single table. I can also use composite indexes like `(type, product)` to speed up filtering and sorting.

Queries are simpler too. Filtering by type is just a basic column lookup, and when I need to get all tasks for a product across different types, there's no need for JOINs. Aggregations work the same way regardless of task type.

For bulk operations, this setup is much better. The seed script runs faster, and I can update multiple task types in one query. Schema changes are also easier since I'm only dealing with one table.

The downside is that some columns will be NULL for certain task types (like `scheduled_date` only being used for installation tasks). But PostgreSQL handles sparse columns well, and the performance gains are worth it.

### Testing

The tests in `djangoTask/test_api.py` cover this design by checking that filtering works across all task types, type-specific fields are handled correctly, the `key_date` property picks the right date field based on type, and queries perform well.

## Database Indexes and Optimized Filters

### Indexes Defined

The `Task` model includes the following indexes for query optimization:

1. **Single Column Indexes:**
   - `type` (with `db_index=True` on the field)
   - `product` (with `db_index=True` on the ForeignKey)
   - `house` (with `db_index=True` on the ForeignKey)
   - `foundation` (with `db_index=True` on the ForeignKey)

2. **Composite Indexes:**
   - `(type, product)` - Optimizes queries filtering by both type and product

### Optimized Filters

The following filters are optimized through indexes:

- **`type` filter**: Uses the `type` index for fast exact matches
- **`product__reference` filter**: Uses the `product` ForeignKey index, then filters by reference
- **`house` filter**: Uses the `house` ForeignKey index
- **`foundation` filter**: Uses the `foundation` ForeignKey index
- **Combined `type` + `product` filter**: Uses the composite `(type, product)` index for optimal performance

### Query Optimization

The `TaskViewSet` uses `select_related()` to optimize foreign key lookups:

```python
qs = Task.objects.all().select_related('product', 'house', 'foundation')
```

This reduces N+1 query problems by fetching related objects in a single query.


## Project Structure

```
.
├── config/              # Django project settings
│   ├── settings.py      # Application settings
│   └── urls.py          # Root URL configuration
├── djangoTask/          # Main application
│   ├── models.py        # Database models
│   ├── views.py         # API viewset
│   ├── serializers.py   # DRF serializers
│   ├── urls.py          # App URL routing
│   ├── test_api.py      # API test suite
│   └── management/
│       └── commands/
│           └── seed.py  # Database seeding command
├── manage.py            # Django management script
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## Dependencies

- **Django 6.0**: Web framework
- **djangorestframework 3.16.1**: REST API framework
- **django-filter 25.2**: Advanced filtering for DRF
- **psycopg2-binary 2.9.11**: PostgreSQL adapter
- **Faker 38.2.0**: Test data generation
- **python-dotenv 1.2.1**: Environment variable management

