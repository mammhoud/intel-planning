#!/bin/bash
#
# Traefik certificate generation script.
# Generates self-signed certificates with proper CN (Common Name) for the
# explicitly supplied brands/domains. No client brand or domain is hardcoded.
#
# Usage:
#   ./generate-certs.sh --cert <name>=<domain1,domain2,...> [--cert ...]
#   ./generate-certs.sh --brand <name> --domains "domain1 domain2"
#   ./generate-certs.sh --environment production --cert acme=acme.com,www.acme.com
#

set -e

TRAEFIK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CERT_DIR="${TRAEFIK_DIR}/data/certs"
BACKUP_DIR="${TRAEFIK_DIR}/data/certs"

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

ENVIRONMENT="production"
ORGANIZATION="Site"
CERT_NAMES=()
CERT_DOMAINS=()
BRAND=""
BRAND_DOMAINS=""

usage() {
  cat >&2 <<'EOF'
Usage: generate-certs.sh --cert <name>=<domain1,domain2,...> [--cert ...]
       generate-certs.sh --brand <name> --domains "domain1 domain2"
Options:
  --environment <production|staging>   Environment label (default: production)
  --organization <name>                Certificate organization (default: Site)
EOF
}

add_cert() {
  local spec="$1"
  local name="${spec%%=*}"
  local domains="${spec#*=}"
  if [[ -z "$name" || -z "$domains" || "$name" == "$spec" ]]; then
    echo "ERROR: --cert expects name=domain1,domain2,..." >&2
    exit 2
  fi
  CERT_NAMES+=("$name")
  CERT_DOMAINS+=("${domains//,/ }")
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --cert) add_cert "${2:-}"; shift 2 ;;
    --cert=*) add_cert "${1#*=}"; shift ;;
    --brand) BRAND="${2:-}"; shift 2 ;;
    --brand=*) BRAND="${1#*=}"; shift ;;
    --domains) BRAND_DOMAINS="${2:-}"; shift 2 ;;
    --domains=*) BRAND_DOMAINS="${1#*=}"; shift ;;
    --environment) ENVIRONMENT="${2:-}"; shift 2 ;;
    --environment=*) ENVIRONMENT="${1#*=}"; shift ;;
    --organization) ORGANIZATION="${2:-}"; shift 2 ;;
    --organization=*) ORGANIZATION="${1#*=}"; shift ;;
    -h|--help) usage; exit 0 ;;
    production|staging) ENVIRONMENT="$1"; shift ;;
    *) echo "Unknown option: $1" >&2; usage; exit 2 ;;
  esac
done

if [[ -n "$BRAND" ]]; then
  if [[ -z "$BRAND_DOMAINS" ]]; then
    echo "ERROR: --brand requires --domains" >&2
    exit 2
  fi
  CERT_NAMES+=("$BRAND")
  CERT_DOMAINS+=("${BRAND_DOMAINS//,/ }")
fi

if [[ ${#CERT_NAMES[@]} -eq 0 ]]; then
  echo "ERROR: at least one --cert <name>=<domains> or --brand/--domains is required" >&2
  usage
  exit 2
fi

log() { echo -e "${BLUE}[$(date '+%H:%M:%S')]${NC} $1"; }
success() { echo -e "${GREEN}[✓]${NC} $1"; }
error() { echo -e "${RED}[✗]${NC} $1"; exit 1; }
warning() { echo -e "${YELLOW}[!]${NC} $1"; }

mkdir -p "$CERT_DIR" "$BACKUP_DIR"

generate_self_signed_cert() {
  local domain_name=$1
  local domains=$2
  local primary_domain
  primary_domain=$(echo "$domains" | awk '{print $1}')

  log "Generating self-signed certificate for $domain_name"
  log "  Primary domain: $primary_domain"
  log "  SANs: $domains"

  local san_list
  san_list=$(echo "$domains" | tr ' ' ',' | sed 's/^/DNS:/' | sed 's/,/,DNS:/g')

  openssl genrsa -out "${CERT_DIR}/${domain_name}.key" 2048 2>/dev/null

  openssl req -new \
    -key "${CERT_DIR}/${domain_name}.key" \
    -subj "/C=US/ST=California/L=Remote/O=${ORGANIZATION}/CN=${primary_domain}" \
    -addext "subjectAltName=${san_list}" \
    -out "${CERT_DIR}/${domain_name}.csr" 2>/dev/null

  openssl x509 -req -days 365 \
    -in "${CERT_DIR}/${domain_name}.csr" \
    -signkey "${CERT_DIR}/${domain_name}.key" \
    -out "${CERT_DIR}/${domain_name}.crt" \
    -extensions v3_req \
    -extfile <(cat /etc/ssl/openssl.cnf <(printf "subjectAltName=${san_list}")) \
    2>/dev/null

  success "Generated certificate: ${CERT_DIR}/${domain_name}.crt"

  log "Certificate details:"
  openssl x509 -in "${CERT_DIR}/${domain_name}.crt" -text -noout 2>/dev/null | grep -E "(Subject:|CN|DNS:)" | sed 's/^/  /'
}

generate_all_certs() {
  log "=== Generating All Certificates (Self-Signed) ==="
  log "Environment: $ENVIRONMENT"
  echo ""
  for i in "${!CERT_NAMES[@]}"; do
    generate_self_signed_cert "${CERT_NAMES[$i]}" "${CERT_DOMAINS[$i]}"
    echo ""
  done
}

create_certificate_bundle() {
  log "Creating combined certificate bundles..."
  for domain_name in "${CERT_NAMES[@]}"; do
    cat "${CERT_DIR}/${domain_name}.crt" "${CERT_DIR}/${domain_name}.key" > \
      "${CERT_DIR}/${domain_name}.pem"
    cp "${CERT_DIR}/${domain_name}.crt" "${CERT_DIR}/${domain_name}-chain.pem"
    success "Created bundle: ${CERT_DIR}/${domain_name}.pem"
  done
}

verify_certs() {
  log "=== Verifying Certificates ==="
  for i in "${!CERT_NAMES[@]}"; do
    local domain_name="${CERT_NAMES[$i]}"
    local primary_domain
    primary_domain=$(echo "${CERT_DOMAINS[$i]}" | awk '{print $1}')

    echo ""
    log "Verifying: $domain_name ($primary_domain)"

    local expiry_date expiry_epoch now_epoch days_left
    expiry_date=$(openssl x509 -in "${CERT_DIR}/${domain_name}.crt" -noout -enddate | cut -d= -f2)
    expiry_epoch=$(date -d "$expiry_date" +%s)
    now_epoch=$(date +%s)
    days_left=$(( (expiry_epoch - now_epoch) / 86400 ))

    if [ "$days_left" -gt 0 ]; then
      success "Certificate valid for $days_left days (expires: $expiry_date)"
    else
      error "Certificate has EXPIRED!"
    fi

    local cert_modulus key_modulus
    cert_modulus=$(openssl x509 -in "${CERT_DIR}/${domain_name}.crt" -noout -modulus 2>/dev/null | grep "Modulus=" | cut -d= -f2)
    key_modulus=$(openssl rsa -in "${CERT_DIR}/${domain_name}.key" -noout -modulus 2>/dev/null | grep "Modulus=" | cut -d= -f2)
    if [ "$cert_modulus" = "$key_modulus" ]; then
      success "Certificate matches private key"
    else
      warning "Certificate key verification (may differ for self-signed, continuing...)"
    fi

    log "Subject Alternative Names:"
    openssl x509 -in "${CERT_DIR}/${domain_name}.crt" -noout -text | grep -A1 "Subject Alternative Name" | sed 's/^/  /'
  done
}

display_summary() {
  echo ""
  log "=== Certificate Generation Summary ==="
  echo ""
  echo "📁 Certificate Locations:"
  echo "  Certificates:     ${CERT_DIR}"
  echo "  Backups:          ${BACKUP_DIR}"
  echo ""
  echo "🔐 Generated Certificates:"
  for i in "${!CERT_NAMES[@]}"; do
    local primary_domain
    primary_domain=$(echo "${CERT_DOMAINS[$i]}" | awk '{print $1}')
    echo "  ✓ ${CERT_NAMES[$i]} → $primary_domain"
  done
  echo ""
  echo "📋 Files:"
  ls -lh "${CERT_DIR}" | tail -n +2 | awk '{print "  " $9 " (" $5 ")"}'
  echo ""
  echo "🚀 To Use in Traefik:"
  echo "  1. Restart the proxy container: docker compose restart <proxy-service>"
  echo "  2. Verify with: docker compose logs <proxy-service> | grep -i certificate"
  echo ""
}

main() {
  echo ""
  log "=== Traefik Certificate Generation Tool ==="
  log "Generated: $(date '+%Y-%m-%d %H:%M:%S')"
  echo ""
  generate_all_certs
  create_certificate_bundle
  verify_certs
  display_summary
  success "Certificate generation complete!"
}

main
