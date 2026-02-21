# ACC to Braze Migration Tool

A full-stack web application for migrating Adobe Campaign Classic (ACC) HTML templates to Braze by converting ACC scriptlet syntax to Braze LIQUID syntax.

## 🎯 Overview

This tool automates the migration process from Adobe Campaign Classic to Braze by:
1. **Exporting** HTML templates and content blocks from ACC via API
2. **Converting** ACC scriptlet syntax to Braze LIQUID syntax
3. **Uploading** converted templates to Braze content library

## 🏗️ Architecture

### Backend (Python/FastAPI)
- **Conversion Engine**: Intelligent ACC to LIQUID scriptlet converter
- **Mock APIs**: Simulates ACC export and Braze upload (ready for production API integration)
- **MongoDB**: Stores templates, configurations, and migration logs
- **RESTful API**: Complete CRUD operations for templates

### Frontend (React)
- **Dashboard**: Real-time migration statistics and recent activity
- **Templates Manager**: Export, view, and manage ACC templates
- **Conversion Workspace**: Side-by-side diff viewer with detailed conversion logs
- **Configuration**: Store ACC and Braze API credentials

## 🚀 Features

### ✅ Scriptlet Conversion Support

The conversion engine handles various ACC scriptlet patterns:

| ACC Syntax | Braze LIQUID | Description |
|------------|--------------|-------------|
| `<%= recipient.firstName %>` | `{{ ${first_name} }}` | Simple field insertion |
| `<% if (condition) { %>` | `{% if condition %}` | Conditional statements |
| `<% } else { %>` | `{% else %}` | Else clauses |
| `<% } %>` | `{% endif %}` | Closing conditionals |
| `<%@ foreach object="list" item="item" %>` | `{% for item in list %}` | Loop statements |
| `<%@ end %>` | `{% endfor %}` | Loop closing |
| `<%@ include view="block" %>` | `{{ content_blocks.${block} }}` | Content blocks |
| `<%@ value object="x" xpath="@y" %>` | `{{ x.y }}` | Value extraction |

### 📊 Dashboard
- Live statistics (total, pending, converted, uploaded)
- Recent migration activity feed
- Quick action shortcuts

### 🔄 Template Management
- One-click export from ACC (mocked)
- Template listing with status badges
- Individual template conversion
- Bulk conversion support

### 🎨 Conversion Workspace
- Monaco-style split-pane diff viewer
- Dark mode code editor for reduced eye strain
- Detailed conversion log with before/after comparisons
- Real-time conversion feedback

### ⚙️ Configuration
- Secure credential storage for ACC API
- Braze API configuration
- Mock mode indicator

## 🛠️ Tech Stack

**Backend:**
- Python 3.11
- FastAPI
- MongoDB (via PyMongo)
- Beautiful Soup (HTML parsing)
- Pydantic (data validation)

**Frontend:**
- React 18
- React Router (navigation)
- Phosphor Icons
- Framer Motion (animations)
- Sonner (toast notifications)
- Custom CSS (Swiss design system)

## 📦 Installation

### Prerequisites
- Python 3.11+
- Node.js 16+
- MongoDB
- Yarn

### Backend Setup
```bash
cd /app/backend
pip install -r requirements.txt
```

### Frontend Setup
```bash
cd /app/frontend
yarn install
```

## 🏃 Running the App

The app is configured to run via Supervisor:

```bash
# Restart services
sudo supervisorctl restart backend frontend

# Check status
sudo supervisorctl status

# View logs
tail -f /var/log/supervisor/backend.*.log
tail -f /var/log/supervisor/frontend.*.log
```

## 🔗 API Endpoints

### Templates
- `GET /api/templates` - List all templates
- `GET /api/templates/{id}` - Get single template
- `POST /api/templates` - Create new template
- `DELETE /api/templates/{id}` - Delete template

### ACC Integration
- `POST /api/acc/export` - Export templates from ACC (mocked)

### Conversion
- `POST /api/convert` - Convert single template
- `POST /api/convert/bulk` - Bulk convert templates

### Braze Integration
- `POST /api/braze/upload` - Upload converted template to Braze (mocked)

### Configuration
- `GET /api/config` - Get API configuration
- `POST /api/config` - Update API configuration

### Stats & Monitoring
- `GET /api/stats` - Dashboard statistics
- `GET /api/migrations` - Migration history

## 🧪 Sample Templates

The app includes 3 mock ACC templates:
1. **Welcome Email** - Personalized greeting with conditional premium benefits
2. **Product Recommendations** - Email with product list iteration
3. **Newsletter Header Block** - Multilingual header with includes

## 🎨 Design System

Based on "The Performance Pro" archetype with:
- **Typography**: Chivo (headings), Manrope (body), JetBrains Mono (code)
- **Colors**: Swiss minimalism with Adobe Red (#E31C2D) and Braze Coral (#FF4D4D)
- **Layout**: Bento Grid dashboard, Monaco-style split panes
- **No gradients**: Solid colors for professional enterprise feel

## 🔮 Future Enhancements

### Production Ready Features
1. **Real API Integration**
   - Connect to actual ACC API endpoints
   - Implement Braze API for content upload
   - OAuth authentication for both platforms

2. **Advanced Conversion**
   - Custom conversion rule engine
   - Template preview rendering
   - Validation before upload
   - Rollback functionality

3. **Enterprise Features**
   - Multi-user support with role-based access
   - Audit logs and compliance tracking
   - Batch scheduling and automation
   - Template versioning

4. **Azure Functions**
   - Deploy conversion engine as serverless function
   - Webhook-triggered migrations
   - Scheduled batch processing

## 📝 Development Notes

### Environment Variables

**Backend** (`/app/backend/.env`):
```
MONGO_URL=<mongodb-connection-string>
DB_NAME=acc_braze_migration
```

**Frontend** (`/app/frontend/.env`):
```
REACT_APP_BACKEND_URL=<backend-api-url>
```

### Conversion Logic

The converter (`/app/backend/converter.py`) uses regex-based pattern matching to identify and transform ACC scriptlets. Key methods:
- `_convert_simple_fields()`: Field insertions
- `_convert_conditionals()`: If/else logic
- `_convert_loops()`: Foreach iterations
- `_convert_includes()`: Content block references
- `_convert_value_directives()`: XPath value extraction

## 🤝 Contributing

For production deployment:
1. Replace mock ACC/Braze API calls with real implementations
2. Add authentication/authorization
3. Implement error recovery and retry logic
4. Add comprehensive test coverage
5. Set up CI/CD pipeline

## 📄 License

Built with Emergent AI Platform

---

**Demo URL**: https://scriptlet-bridge.preview.emergentagent.com/

For questions or support, refer to the inline documentation in the codebase.
