#!/bin/bash

# Menilinks BI Platform Deployment Script
# This script deploys the BI platform to production

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="menilinks-bi-platform"
DOCKER_REGISTRY="your-registry.com"
VERSION=$(date +%Y%m%d_%H%M%S)

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check if Docker is installed
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    # Check if Docker Compose is installed
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed"
        exit 1
    fi
    
    # Check if kubectl is installed (for Kubernetes deployment)
    if ! command -v kubectl &> /dev/null; then
        log_warning "kubectl is not installed - Kubernetes deployment will be skipped"
    fi
    
    log_success "Prerequisites check completed"
}

# Build Docker images
build_images() {
    log_info "Building Docker images..."
    
    # Build backend image
    log_info "Building backend image..."
    docker build -t ${DOCKER_REGISTRY}/${PROJECT_NAME}-backend:${VERSION} ./backend
    docker tag ${DOCKER_REGISTRY}/${PROJECT_NAME}-backend:${VERSION} ${DOCKER_REGISTRY}/${PROJECT_NAME}-backend:latest
    
    # Build frontend image
    log_info "Building frontend image..."
    docker build -t ${DOCKER_REGISTRY}/${PROJECT_NAME}-frontend:${VERSION} ./frontend
    docker tag ${DOCKER_REGISTRY}/${PROJECT_NAME}-frontend:${VERSION} ${DOCKER_REGISTRY}/${PROJECT_NAME}-frontend:latest
    
    # Build Airflow image
    log_info "Building Airflow image..."
    docker build -t ${DOCKER_REGISTRY}/${PROJECT_NAME}-airflow:${VERSION} ./airflow
    docker tag ${DOCKER_REGISTRY}/${PROJECT_NAME}-airflow:${VERSION} ${DOCKER_REGISTRY}/${PROJECT_NAME}-airflow:latest
    
    log_success "Docker images built successfully"
}

# Push Docker images
push_images() {
    log_info "Pushing Docker images to registry..."
    
    # Push backend image
    docker push ${DOCKER_REGISTRY}/${PROJECT_NAME}-backend:${VERSION}
    docker push ${DOCKER_REGISTRY}/${PROJECT_NAME}-backend:latest
    
    # Push frontend image
    docker push ${DOCKER_REGISTRY}/${PROJECT_NAME}-frontend:${VERSION}
    docker push ${DOCKER_REGISTRY}/${PROJECT_NAME}-frontend:latest
    
    # Push Airflow image
    docker push ${DOCKER_REGISTRY}/${PROJECT_NAME}-airflow:${VERSION}
    docker push ${DOCKER_REGISTRY}/${PROJECT_NAME}-airflow:latest
    
    log_success "Docker images pushed successfully"
}

# Deploy to Kubernetes
deploy_kubernetes() {
    if ! command -v kubectl &> /dev/null; then
        log_warning "Skipping Kubernetes deployment - kubectl not available"
        return
    fi
    
    log_info "Deploying to Kubernetes..."
    
    # Update image tags in Kubernetes manifests
    sed -i "s|IMAGE_TAG|${VERSION}|g" k8s/*.yaml
    
    # Apply Kubernetes manifests
    kubectl apply -f k8s/
    
    # Wait for deployment to be ready
    log_info "Waiting for deployment to be ready..."
    kubectl rollout status deployment/${PROJECT_NAME}-backend
    kubectl rollout status deployment/${PROJECT_NAME}-frontend
    kubectl rollout status deployment/${PROJECT_NAME}-airflow
    
    log_success "Kubernetes deployment completed"
}

# Deploy with Docker Compose
deploy_docker_compose() {
    log_info "Deploying with Docker Compose..."
    
    # Stop existing containers
    docker-compose down
    
    # Pull latest images
    docker-compose pull
    
    # Start services
    docker-compose up -d
    
    # Wait for services to be ready
    log_info "Waiting for services to be ready..."
    sleep 30
    
    # Check service health
    check_service_health
    
    log_success "Docker Compose deployment completed"
}

# Check service health
check_service_health() {
    log_info "Checking service health..."
    
    # Check backend
    if curl -f http://localhost:8000/health/ > /dev/null 2>&1; then
        log_success "Backend service is healthy"
    else
        log_error "Backend service is not responding"
        return 1
    fi
    
    # Check frontend
    if curl -f http://localhost:3000/ > /dev/null 2>&1; then
        log_success "Frontend service is healthy"
    else
        log_error "Frontend service is not responding"
        return 1
    fi
    
    # Check Airflow
    if curl -f http://localhost:8080/ > /dev/null 2>&1; then
        log_success "Airflow service is healthy"
    else
        log_error "Airflow service is not responding"
        return 1
    fi
}

# Run database migrations
run_migrations() {
    log_info "Running database migrations..."
    
    docker-compose exec backend python manage.py migrate
    
    log_success "Database migrations completed"
}

# Load sample data
load_sample_data() {
    log_info "Loading sample data..."
    
    docker-compose exec backend python scripts/load_sample_data.py
    
    log_success "Sample data loaded successfully"
}

# Create backup
create_backup() {
    log_info "Creating backup..."
    
    BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p ${BACKUP_DIR}
    
    # Backup database
    docker-compose exec postgres pg_dump -U postgres menilinks_bi > ${BACKUP_DIR}/database.sql
    
    # Backup uploaded files
    tar -czf ${BACKUP_DIR}/media.tar.gz backend/media/
    
    log_success "Backup created in ${BACKUP_DIR}"
}

# Main deployment function
main() {
    log_info "Starting deployment of Menilinks BI Platform..."
    
    # Parse command line arguments
    DEPLOYMENT_TYPE=${1:-docker-compose}
    
    case $DEPLOYMENT_TYPE in
        "kubernetes")
            log_info "Deploying to Kubernetes..."
            check_prerequisites
            build_images
            push_images
            deploy_kubernetes
            ;;
        "docker-compose")
            log_info "Deploying with Docker Compose..."
            check_prerequisites
            build_images
            deploy_docker_compose
            run_migrations
            ;;
        "update")
            log_info "Updating existing deployment..."
            check_prerequisites
            build_images
            deploy_docker_compose
            run_migrations
            ;;
        "backup")
            log_info "Creating backup..."
            create_backup
            ;;
        "sample-data")
            log_info "Loading sample data..."
            load_sample_data
            ;;
        *)
            log_error "Invalid deployment type. Use: kubernetes, docker-compose, update, backup, or sample-data"
            exit 1
            ;;
    esac
    
    log_success "Deployment completed successfully!"
    
    # Display access information
    echo ""
    echo "🎉 Deployment Summary:"
    echo "======================"
    echo "Version: ${VERSION}"
    echo "Frontend: http://localhost:3000"
    echo "Backend API: http://localhost:8000"
    echo "API Documentation: http://localhost:8000/api/docs/"
    echo "Airflow: http://localhost:8080"
    echo ""
    echo "Default credentials:"
    echo "- Admin: admin/admin123"
    echo "- Operator: operator/operator123"
    echo "- Manager: manager/manager123"
}

# Run main function with all arguments
main "$@" 