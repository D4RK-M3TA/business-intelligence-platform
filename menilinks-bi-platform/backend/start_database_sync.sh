#!/bin/bash

# Database Synchronization Service Startup Script
# Menilinks BI Platform

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$PROJECT_ROOT/bivenv"
LOG_FILE="$PROJECT_ROOT/database_sync.log"
PID_FILE="$PROJECT_ROOT/database_sync.pid"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if service is running
is_running() {
    if [ -f "$PID_FILE" ]; then
        pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0
        else
            rm -f "$PID_FILE"
        fi
    fi
    return 1
}

# Function to start the service
start_service() {
    print_status "Starting Database Synchronization Service..."
    
    if is_running; then
        print_warning "Service is already running (PID: $(cat $PID_FILE))"
        return 1
    fi
    
    # Activate virtual environment
    if [ ! -d "$VENV_PATH" ]; then
        print_error "Virtual environment not found at $VENV_PATH"
        print_status "Please run: python3 -m venv bivenv"
        return 1
    fi
    
    # Install dependencies if needed
    if [ ! -f "$VENV_PATH/bin/python" ]; then
        print_error "Virtual environment is not properly set up"
        return 1
    fi
    
    # Check if required packages are installed
    if ! "$VENV_PATH/bin/python" -c "import watchdog" 2>/dev/null; then
        print_status "Installing required packages..."
        "$VENV_PATH/bin/pip" install -r requirements_database.txt
    fi
    
    # Create log directory
    mkdir -p "$(dirname "$LOG_FILE")"
    
    # Start the service
    cd "$PROJECT_ROOT"
    nohup "$VENV_PATH/bin/python" database_sync_service.py > "$LOG_FILE" 2>&1 &
    echo $! > "$PID_FILE"
    
    sleep 2
    
    if is_running; then
        print_success "Database Synchronization Service started successfully (PID: $(cat $PID_FILE))"
        print_status "Log file: $LOG_FILE"
        return 0
    else
        print_error "Failed to start service"
        return 1
    fi
}

# Function to stop the service
stop_service() {
    print_status "Stopping Database Synchronization Service..."
    
    if [ -f "$PID_FILE" ]; then
        pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            kill "$pid"
            sleep 2
            
            if ps -p "$pid" > /dev/null 2>&1; then
                print_warning "Service did not stop gracefully, forcing termination..."
                kill -9 "$pid"
            fi
            
            rm -f "$PID_FILE"
            print_success "Service stopped successfully"
        else
            print_warning "Service was not running"
            rm -f "$PID_FILE"
        fi
    else
        print_warning "PID file not found, service may not be running"
    fi
}

# Function to restart the service
restart_service() {
    print_status "Restarting Database Synchronization Service..."
    stop_service
    sleep 2
    start_service
}

# Function to show service status
show_status() {
    print_status "Database Synchronization Service Status:"
    
    if is_running; then
        pid=$(cat "$PID_FILE")
        print_success "Service is running (PID: $pid)"
        
        # Show recent log entries
        if [ -f "$LOG_FILE" ]; then
            print_status "Recent log entries:"
            tail -n 10 "$LOG_FILE" | sed 's/^/  /'
        fi
        
        # Show database status
        print_status "Database status:"
        cd "$PROJECT_ROOT"
        "$VENV_PATH/bin/python" database_sync_service.py --status
    else
        print_warning "Service is not running"
    fi
}

# Function to show logs
show_logs() {
    if [ -f "$LOG_FILE" ]; then
        if [ "$1" = "-f" ]; then
            print_status "Following log file (Ctrl+C to stop):"
            tail -f "$LOG_FILE"
        else
            print_status "Recent log entries:"
            tail -n 50 "$LOG_FILE"
        fi
    else
        print_warning "Log file not found: $LOG_FILE"
    fi
}

# Function to show help
show_help() {
    echo "Database Synchronization Service Management Script"
    echo ""
    echo "Usage: $0 {start|stop|restart|status|logs|help}"
    echo ""
    echo "Commands:"
    echo "  start     Start the database synchronization service"
    echo "  stop      Stop the database synchronization service"
    echo "  restart   Restart the database synchronization service"
    echo "  status    Show service status and database information"
    echo "  logs      Show recent log entries"
    echo "  logs -f   Follow log file in real-time"
    echo "  help      Show this help message"
    echo ""
    echo "Configuration:"
    echo "  Project Root: $PROJECT_ROOT"
    echo "  Virtual Env:  $VENV_PATH"
    echo "  Log File:     $LOG_FILE"
    echo "  PID File:     $PID_FILE"
}

# Main script logic
case "$1" in
    start)
        start_service
        ;;
    stop)
        stop_service
        ;;
    restart)
        restart_service
        ;;
    status)
        show_status
        ;;
    logs)
        show_logs "$2"
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac
