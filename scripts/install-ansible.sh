#!/usr/bin/env bash
set -euo pipefail

if command -v rpm >/dev/null && command -v dnf5 >/dev/null; then
    if ! rpm -q --quiet ansible; then
        sudo dnf5 install -y ansible
    fi
fi

if ! command -v ansible-playbook >/dev/null; then
    echo "Не найден ansible-playbook. Для автоматической установки пакета ansible нужны RPM и DNF5." >&2
    exit 1
fi
