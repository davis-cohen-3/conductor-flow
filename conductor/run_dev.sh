#!/bin/bash
# =============================================================================
# Run Dev Services
# =============================================================================
# Reads service definitions from conductor/project.sh and starts them.
# Background services log to their configured log files.
# The last service (or sole service) runs in the foreground.
#
# Usage: ./conductor/run_dev.sh [--service NAME] [--bg-all]
#   --service NAME  Run only the named service
#   --bg-all        Run all services in background (for Conductor concurrent mode)
# =============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

# Parse args
ONLY_SERVICE=""
BG_ALL=false
while [[ $# -gt 0 ]]; do
    case $1 in
        --service) ONLY_SERVICE="$2"; shift 2 ;;
        --bg-all)  BG_ALL=true; shift ;;
        *)         echo "Unknown option: $1"; exit 1 ;;
    esac
done

# Load project config
PROJECT_CONF="$SCRIPT_DIR/project.sh"
if [ ! -f "$PROJECT_CONF" ]; then
    echo "ERROR: conductor/project.sh not found."
    echo "Copy the template and configure your services."
    exit 1
fi
source "$PROJECT_CONF"

if [ ${#DEV_SERVICES[@]} -eq 0 ]; then
    echo "No services defined in conductor/project.sh"
    echo "Add entries to DEV_SERVICES to get started."
    exit 0
fi

# Use Conductor's port if available
export CONDUCTOR_PORT="${CONDUCTOR_PORT:-}"

# Track background PIDs for cleanup
BG_PIDS=()

cleanup() {
    echo ""
    echo "Shutting down services..."
    for pid in "${BG_PIDS[@]}"; do
        if kill -0 "$pid" 2>/dev/null; then
            kill "$pid" 2>/dev/null
            wait "$pid" 2>/dev/null || true
        fi
    done
    echo "All services stopped."
}
trap cleanup EXIT INT TERM

# Create logs directory
mkdir -p logs

# Pre-run hook
if type pre_run &>/dev/null; then
    pre_run
fi

# Parse and start services
# Format: "name|working_dir|command|port|log_file|env_files"
TOTAL=${#DEV_SERVICES[@]}
STARTED=0

for entry in "${DEV_SERVICES[@]}"; do
    IFS='|' read -r svc_name svc_dir svc_cmd svc_port svc_log svc_envs <<< "$entry"
    STARTED=$((STARTED + 1))

    # Filter by --service if specified
    if [ -n "$ONLY_SERVICE" ] && [ "$svc_name" != "$ONLY_SERVICE" ]; then
        continue
    fi

    IS_LAST=$( [ "$STARTED" -eq "$TOTAL" ] && [ -z "$ONLY_SERVICE" ] && echo true || echo false )

    echo "Starting $svc_name on port $svc_port..."

    # Determine if this runs in foreground or background
    # Last service runs in foreground unless --bg-all is set
    if [ "$IS_LAST" = true ] && [ "$BG_ALL" = false ]; then
        RUN_FG=true
    else
        RUN_FG=false
    fi

    # Build the service runner as a subshell
    run_service() {
        cd "$PROJECT_ROOT/$svc_dir"

        # Source env files
        if [ -n "$svc_envs" ]; then
            IFS=':' read -ra env_list <<< "$svc_envs"
            for env_file in "${env_list[@]}"; do
                env_path="$PROJECT_ROOT/$env_file"
                if [ -f "$env_path" ]; then
                    set -a
                    source "$env_path"
                    set +a
                fi
            done
        fi

        # Activate Python venv if one exists in working dir
        if [ -d "$PROJECT_ROOT/$svc_dir/.venv" ]; then
            source "$PROJECT_ROOT/$svc_dir/.venv/bin/activate"
        elif [ -d "$PROJECT_ROOT/venv" ] && [ "$svc_dir" = "." ]; then
            source "$PROJECT_ROOT/venv/bin/activate"
        fi

        export PORT="$svc_port"

        # Run the command
        eval "$svc_cmd"
    }

    if [ "$RUN_FG" = true ]; then
        echo "  $svc_name running in foreground (port $svc_port)"
        run_service
    else
        (run_service) > "$PROJECT_ROOT/$svc_log" 2>&1 &
        svc_pid=$!
        BG_PIDS+=("$svc_pid")

        sleep 1
        if kill -0 "$svc_pid" 2>/dev/null; then
            echo "  $svc_name started (PID: $svc_pid, log: $svc_log)"
        else
            echo "  WARNING: $svc_name failed to start. Check $svc_log"
        fi
    fi
done

# If --bg-all, wait for all background processes
if [ "$BG_ALL" = true ] || [ -n "$ONLY_SERVICE" ]; then
    if [ ${#BG_PIDS[@]} -gt 0 ]; then
        echo ""
        echo "All services running in background. Press Ctrl+C to stop."
        wait "${BG_PIDS[@]}"
    fi
fi
