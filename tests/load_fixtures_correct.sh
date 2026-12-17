#!/bin/bash

##############################################################################
# Production Fixture Loading Script - Corrected Version
# Loads all fixtures using Django's loaddata command
##############################################################################

set -e

echo "🚀 Starting Production Fixture Loading"
echo "========================================"
echo ""

# Configuration
CONTAINER="structa-ctc-website"
FIXTURES_DIR="/app/tests/fixtures/by-model"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_FILE="fixture_loading_${TIMESTAMP}.log"

# Color codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Helper functions
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

success() {
    echo -e "${GREEN}✅ $1${NC}" | tee -a "$LOG_FILE"
}

warning() {
    echo -e "${YELLOW}⚠️  $1${NC}" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}❌ $1${NC}" | tee -a "$LOG_FILE"
}

# Load fixtures using Django command
load_fixture() {
    local fixture_name=$1
    local fixture_path=$2
    
    log "Loading: $fixture_name"
    
    if docker exec "$CONTAINER" python manage.py loaddata "$fixture_path" >> "$LOG_FILE" 2>&1; then
        success "Loaded: $fixture_name"
    else
        warning "Issue loading: $fixture_name (may already exist or have dependencies)"
    fi
}

# Main loading sequence
echo "📦 Loading Fixtures in Dependency Order" | tee -a "$LOG_FILE"
echo "" | tee -a "$LOG_FILE"

# Step 1: Load core models (permissions, groups, locales)
log "Step 1/5: Loading authentication and core models..."
load_fixture "Permissions" "$FIXTURES_DIR/auth/auth-permission"
load_fixture "Groups" "$FIXTURES_DIR/auth/auth-group"
load_fixture "Users" "$FIXTURES_DIR/auth/auth-user"
load_fixture "Locales" "$FIXTURES_DIR/wagtailcore/wagtailcore-locale"
load_fixture "Site" "$FIXTURES_DIR/wagtailcore/wagtailcore-site"
echo "" | tee -a "$LOG_FILE"

# Step 2: Load page structure
log "Step 2/5: Loading page structure..."
load_fixture "Base Pages" "$FIXTURES_DIR/wagtailcore/wagtailcore-page"
load_fixture "Collections" "$FIXTURES_DIR/wagtailcore/wagtailcore-collection"
load_fixture "Group Collection Permissions" "$FIXTURES_DIR/wagtailcore/wagtailcore-groupcollectionpermission"
load_fixture "Group Page Permissions" "$FIXTURES_DIR/wagtailcore/wagtailcore-grouppagepermission"
echo "" | tee -a "$LOG_FILE"

# Step 3: Load images
log "Step 3/5: Loading images and renditions..."
load_fixture "Images" "$FIXTURES_DIR/wagtailimages/wagtailimages-image"
load_fixture "Image Renditions" "$FIXTURES_DIR/wagtailimages/wagtailimages-rendition"
echo "" | tee -a "$LOG_FILE"

# Step 4: Load page content
log "Step 4/5: Loading page content..."
load_fixture "Homepage" "$FIXTURES_DIR/wagtailcore/pages-homepage"
load_fixture "About Page" "$FIXTURES_DIR/wagtailcore/pages-aboutpage"
load_fixture "Contact Page" "$FIXTURES_DIR/wagtailcore/pages-contactpage"
load_fixture "Team Page" "$FIXTURES_DIR/wagtailcore/pages-teampage"
load_fixture "Courses Page" "$FIXTURES_DIR/wagtailcore/lms-coursespage"
echo "" | tee -a "$LOG_FILE"

# Step 5: Load workflows and metadata
log "Step 5/5: Loading workflows and metadata..."
load_fixture "Workflows" "$FIXTURES_DIR/wagtailcore/wagtailcore-workflow"
load_fixture "Workflow Pages" "$FIXTURES_DIR/wagtailcore/wagtailcore-workflowpage"
load_fixture "Workflow Tasks" "$FIXTURES_DIR/wagtailcore/wagtailcore-workflowtask"
load_fixture "Group Approval Tasks" "$FIXTURES_DIR/wagtailcore/wagtailcore-groupapprovaltask"
load_fixture "Tasks" "$FIXTURES_DIR/wagtailcore/wagtailcore-task"
load_fixture "Page Log Entries" "$FIXTURES_DIR/wagtailcore/wagtailcore-pagelogentry"
load_fixture "Model Log Entries" "$FIXTURES_DIR/wagtailcore/wagtailcore-modellogentry"
load_fixture "Revisions" "$FIXTURES_DIR/wagtailcore/wagtailcore-revision"
load_fixture "Reference Index" "$FIXTURES_DIR/wagtailcore/wagtailcore-referenceindex"
load_fixture "Page Subscriptions" "$FIXTURES_DIR/wagtailcore/wagtailcore-pagesubscription"
load_fixture "Organization" "$FIXTURES_DIR/handlers/handlers-organization"
load_fixture "Activity Types" "$FIXTURES_DIR/modules/modules-activitytype"
load_fixture "Status Choices" "$FIXTURES_DIR/modules/modules-statuschoice"
load_fixture "Derived Status" "$FIXTURES_DIR/modules/modules-derivedstatus"
echo "" | tee -a "$LOG_FILE"

# Verification
echo "" | tee -a "$LOG_FILE"
log "Verifying fixture load..."
echo "" | tee -a "$LOG_FILE"

# Check page count
PAGE_COUNT=$(docker exec postgres psql -U admin -d db_structa_ctc -c "SELECT COUNT(*) FROM wagtailcore_page;" 2>/dev/null | grep -E "^[[:space:]]*[0-9]+" | tr -d ' ')

if [ -n "$PAGE_COUNT" ] && [ "$PAGE_COUNT" -gt "2" ]; then
    success "Total pages in database: $PAGE_COUNT"
else
    warning "Pages in database: $PAGE_COUNT (may need manual loading)"
fi

# Check locales
LOCALE_COUNT=$(docker exec postgres psql -U admin -d db_structa_ctc -c "SELECT COUNT(*) FROM wagtail_localize_locale;" 2>/dev/null | grep -E "^[[:space:]]*[0-9]+" | tr -d ' ')

if [ -n "$LOCALE_COUNT" ] && [ "$LOCALE_COUNT" -gt "0" ]; then
    success "Total locales configured: $LOCALE_COUNT"
fi

# Summary
echo "" | tee -a "$LOG_FILE"
echo "========================================" | tee -a "$LOG_FILE"
echo "📊 Loading Summary" | tee -a "$LOG_FILE"
echo "========================================" | tee -a "$LOG_FILE"
log "Fixture loading process completed"
log "Total pages: $PAGE_COUNT"
log "Total locales: $LOCALE_COUNT"
log "Log file: $LOG_FILE"
echo "" | tee -a "$LOG_FILE"

echo "🚀 Restarting web service..." | tee -a "$LOG_FILE"
docker restart "$CONTAINER"
sleep 5

log "✅ Production fixture loading complete!" | tee -a "$LOG_FILE"
echo "" | tee -a "$LOG_FILE"
echo "🎉 Production database update complete!" | tee -a "$LOG_FILE"
echo "" | tee -a "$LOG_FILE"
