#!/usr/bin/env bash

set -euo pipefail
cd "$(dirname "$0")"

case "${1:-}" in
    local) inventory=inventory.local.ini ;;
    ssh)   inventory=inventory.ini ;;
    *)
        echo "Использование: ./setup.sh local|ssh [параметры ansible-playbook]" >&2
        exit 2 ;;
esac
shift

./scripts/install-ansible.sh
mkdir -p logs
exec ansible-playbook -i "$inventory" main.yaml "$@"
