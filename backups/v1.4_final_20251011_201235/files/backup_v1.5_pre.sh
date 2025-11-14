#!/bin/bash
# Backup script executed before starting v1.5 development

set -euo pipefail

TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
BACKUP_ROOT="backups/v1.4_final_${TIMESTAMP}"
FILES_DIR="${BACKUP_ROOT}/files"
DB_DIR="${BACKUP_ROOT}/database"
MANIFEST_FILE="${BACKUP_ROOT}/manifest.txt"

if ! command -v rsync >/dev/null 2>&1; then
  echo "❌ rsync is required for the backup script." >&2
  exit 1
fi

mkdir -p "${FILES_DIR}" "${DB_DIR}"

echo "📦 Creating pre-v1.5 backup in ${BACKUP_ROOT}..."

echo "➡️  Copying application files..."
rsync -a \
  --exclude "backups/" \
  --exclude "__pycache__/" \
  --exclude "*.pyc" \
  --exclude "*.db" \
  --exclude "*.db-journal" \
  ./ "${FILES_DIR}/"

echo "🗄  Backing up database..."
cp instance/csirt_demo.db "${DB_DIR}/csirt_demo.db"

echo "📝 Writing manifest..."
{
  echo "CSIRT Platform Backup - Pre v1.5 Implementation"
  echo "Created: $(date)"
  echo "Backup Directory: ${BACKUP_ROOT}"
  echo ""
  echo "Contents:"
  echo "- Application files copied to ${FILES_DIR}"
  echo "- Database snapshot stored at ${DB_DIR}/csirt_demo.db"
  echo ""
  echo "Verification:"
  echo "- app.py present: $( [ -f "${FILES_DIR}/app.py" ] && echo 'yes' || echo 'no' )"
  echo "- cim_routes.py present: $( [ -f "${FILES_DIR}/cim_routes.py" ] && echo 'yes' || echo 'no' )"
  echo "- templates/cim_app.html present: $( [ -f "${FILES_DIR}/templates/cim_app.html" ] && echo 'yes' || echo 'no' )"
  echo "- Database copied: $( [ -f "${DB_DIR}/csirt_demo.db" ] && echo 'yes' || echo 'no' )"
} > "${MANIFEST_FILE}"

echo "✅ Backup complete."
echo "🧾 Manifest saved to ${MANIFEST_FILE}"
echo "📁 Snapshot available at ${BACKUP_ROOT}"
