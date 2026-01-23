# Connector - GitHub Commit Sync Demo

A lightweight ETL (Extract, Transform, Load) demo application that syncs GitHub commits to JSON files. This is a **proof-of-concept** project designed to demonstrate a flexible data integration pipeline.

<img width="1407" height="1085" alt="Screenshot 2026-01-23 at 11 54 20" src="https://github.com/user-attachments/assets/1380cf7c-2851-4c1b-84ca-37a364a36ed0" />


## ⚠️ Important Notes

- **Demo Purpose Only**: This application is built for demonstration purposes
- **No Authentication**: Anonymous access - no user authentication or authorization
- **No Security Measures**: No CSRF protection, rate limiting, or input validation for production use
- **GitHub API Rate Limits**: Subject to GitHub's anonymous API rate limits (60 requests/hour)
- **Not Production Ready**: Missing security features, error handling, and production configurations

## Features

- **Provider Selection**: Currently supports GitHub (extensible to other providers)
- **Field Mapping**: Select which commit fields to extract (sha, author, message, etc.)
- **Date Filtering**: Filter commits by date range
- **Sync Tracking**: Prevents duplicate data by tracking synced commits
- **JSON Export**: Outputs selected data to JSON files
- **Preview Mode**: Preview commits before syncing

## Architecture

The application follows an ETL pipeline pattern:

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│  Collector  │ ---> │   Mapper    │ ---> │   Writer    │ ---> │  SyncLog    │
│  (Extract)  │      │ (Transform) │      │   (Load)    │      │  (Track)    │
└─────────────┘      └─────────────┘      └─────────────┘      └─────────────┘
```

### Components

- **Collector** (`apps/integration/collector/`): Fetches data from GitHub API with pagination support
- **Mapper** (`apps/integration/mapper/`): Transforms raw API responses to selected fields
- **Writer** (`apps/integration/writer/`): Exports data to JSON files
- **Schema** (`apps/integration/schemas/`): Defines available fields and their mappings
- **SyncLog** (`apps/core/models.py`): Database model to track synced commits

## Workflow

1. **Select Provider**: Choose GitHub as the data source
2. **Enter Repo**: Provide repository name (e.g., `owner/repo`)
3. **Select Fields**: Choose which commit fields to extract
4. **Apply Filters**: (Optional) Set date range filters
5. **Preview**: View commits before syncing
6. **Sync & Write**: Extract, transform, and save to JSON
7. **Track**: Record synced commits to avoid duplicates

## Quick Start

### Local Development

1. **Install Dependencies**

```bash
pip install -r requirements.txt
```

2. **Run Migrations**

```bash
python manage.py migrate
```

3. **Start Server**

```bash
python manage.py runserver
```

4. **Open Browser**

```
http://127.0.0.1:8000
```

### Docker

1. **Build & Run**

```bash
docker-compose up --build
```

2. **Access Application**

```
http://localhost:8000
```

3. **Run Migrations** (first time only)

```bash
docker-compose exec web python manage.py migrate
```

## API Endpoints

| Endpoint                         | Method | Description                       |
| -------------------------------- | ------ | --------------------------------- |
| `/`                              | GET    | Web interface                     |
| `/api/schema/<provider>/fields/` | GET    | Get available fields for provider |
| `/api/preview/commits/`          | GET    | Preview commits without syncing   |
| `/api/sync/commits/`             | POST   | Sync commits and write to JSON    |
| `/api/logs/`                     | GET    | View sync history                 |

### Example API Request

```bash
curl -X POST http://localhost:8000/api/sync/commits/ \
  -H "Content-Type: application/json" \
  -d '{
    "repo_name": "django/django",
    "fields": ["sha", "message", "author_name", "author_date"],
    "only_new": true
  }'
```

### Example Response

```json
{
  "total_fetched": 100,
  "new_synced": 95,
  "written_count": 95,
  "skipped_existing": 5,
  "filepath": "output/commits_20260123_123045.json"
}
```

## Project Structure

```
connectors/
├── apps/
│   ├── core/                    # Core application
│   │   ├── models.py           # SyncLog model
│   │   ├── views.py            # API views
│   │   └── templates/          # Web interface
│   └── integration/            # Integration components
│       ├── collector/          # Data collection
│       │   ├── base.py
│       │   └── github.py
│       ├── mapper/             # Data transformation
│       │   └── base.py
│       ├── schemas/            # Field definitions
│       │   └── github.py
│       ├── writer/             # Data export
│       │   └── base.py
│       └── pipeline.py         # ETL orchestration
├── connector/                   # Django settings
├── output/                      # Generated JSON files
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

## Configuration

### GitHub Token (Optional)

To increase rate limits from 60 to 5000 requests/hour:

1. Generate a [GitHub Personal Access Token](https://github.com/settings/tokens)
2. No scopes/permissions needed for public repos
3. Pass token in API request:

```json
{
  "repo_name": "owner/repo",
  "token": "ghp_your_token_here",
  "fields": ["sha", "message"]
}
```

## Available Fields

- `repo_name` (required)
- `sha` (required, unique identifier)
- `node_id`
- `message`
- `author_name`
- `author_email`
- `author_date`
- `author_login`
- `committer_name`
- `committer_email`
- `committer_date`
- `committer_login`
- `url`
- `html_url`
- `comment_count`
- `verified`
- `parent_shas`

## Limitations

- Anonymous GitHub API: 60 requests/hour
- No background job processing
- SQLite database (not suitable for concurrent writes)
- No data validation or sanitization
- No error recovery mechanisms
- No logging or monitoring

## Extending

### Add New Provider

1. Create schema in `apps/integration/schemas/`
2. Implement collector in `apps/integration/collector/`
3. Create pipeline class in `apps/integration/pipeline.py`
4. Add provider choice in `apps/core/models.py`

### Add New Writer

1. Implement writer class in `apps/integration/writer/`
2. Add writer choice in `apps/core/models.py`
3. Update pipeline to use new writer

## License

MIT License - Free for educational and demonstration purposes

## Disclaimer

This is a demo application and should not be used in production without implementing proper security measures, authentication, rate limiting, error handling, and testing.
