# Backup and Recovery Procedures for Todo Chatbot Application

## 1. Database Backup

### 1.1 Automated Daily Backups
- PostgreSQL database is backed up daily at 2:00 AM UTC
- Backups are stored in encrypted S3 bucket with lifecycle policy
- Retention: 30 days for daily backups, 12 months for monthly backups

### 1.2 Manual Backup Process
```bash
# Connect to the database pod
kubectl exec -it $(kubectl get pods -l app=postgres -o jsonpath='{.items[0].metadata.name}') -- bash

# Create a backup
pg_dump -U postgres -h localhost todo_db > /backup/todo_db_backup_$(date +%Y%m%d_%H%M%S).sql

# Copy backup to persistent storage
kubectl cp postgres-pod:/backup/ backup-location/
```

### 1.3 Backup Verification
- Weekly restore tests to verify backup integrity
- Automated checksum verification of backup files
- Alerts triggered if backup fails or verification fails

## 2. Application Configuration Backup

### 2.1 Kubernetes Resources
- All Kubernetes manifests stored in Git repository
- Automated backup of live cluster state using Velero
- Configuration drift detection using Argo CD

### 2.2 Dapr Component Configurations
- Dapr component configurations stored in Git
- Automated backup of Dapr state stores
- Secrets backed up separately using cloud KMS

## 3. Disaster Recovery Plan

### 3.1 RTO/RPO Targets
- Recovery Time Objective (RTO): 4 hours
- Recovery Point Objective (RPO): 1 hour

### 3.2 Recovery Procedures

#### 3.2.1 Database Recovery
1. Identify the most recent valid backup
2. Restore database from backup:
   ```bash
   # Connect to the database pod
   kubectl exec -it $(kubectl get pods -l app=postgres -o jsonpath='{.items[0].metadata.name}') -- bash
   
   # Restore from backup
   psql -U postgres -h localhost -d todo_db < /backup/todo_db_backup.sql
   ```
3. Verify data integrity
4. Restart dependent services

#### 3.2.2 Application Recovery
1. Deploy infrastructure from latest manifests:
   ```bash
   kubectl apply -f k8s/deployment.yaml
   ```
2. Verify all services are running
3. Run smoke tests to confirm functionality
4. Gradually shift traffic to recovered services

#### 3.2.3 Dapr Recovery
1. Restore Dapr state stores from backup
2. Reconfigure Dapr components
3. Verify pub/sub connectivity
4. Resume event processing

## 4. Backup Storage Locations

### 4.1 Primary Backup Location
- AWS S3 bucket: `todo-chatbot-backups-primary`
- Region: us-east-1
- Encryption: AES-256
- Lifecycle: Transition to Glacier after 30 days

### 4.2 Secondary Backup Location
- AWS S3 bucket: `todo-chatbot-backups-secondary`
- Region: us-west-2
- Purpose: Cross-region disaster recovery
- Replication: Automated from primary location

## 5. Testing Procedures

### 5.1 Monthly DR Tests
- Full disaster recovery simulation
- Database restore verification
- Application functionality testing
- Documentation updates based on findings

### 5.2 Quarterly Full Recovery Tests
- Complete environment restoration
- Performance benchmarking
- RTO/RPO measurement
- Process refinement

## 6. Monitoring and Alerting

### 6.1 Backup Monitoring
- Backup completion alerts
- Storage space alerts
- Verification failure alerts
- Cross-region replication alerts

### 6.2 Recovery Monitoring
- Recovery time tracking
- Data integrity checks
- Service availability monitoring
- Performance degradation alerts

## 7. Roles and Responsibilities

### 7.1 Primary DR Team
- DevOps Engineers: Execute recovery procedures
- Database Administrator: Handle database recovery
- Security Officer: Approve access during recovery

### 7.2 Escalation Contacts
- Primary: DevOps Lead (on-call rotation)
- Secondary: Engineering Manager
- Tertiary: Cloud Provider Support

## 8. Communication Plan

### 8.1 Internal Communication
- Slack channel: #dr-operations
- Conference bridge: Available during DR events
- Status page: Real-time updates for team

### 8.2 Customer Communication
- Status page: https://status.todo-chatbot.com
- Email notifications for extended outages
- Social media updates for major incidents

## 9. Maintenance

### 9.1 Documentation Updates
- Review and update procedures quarterly
- Update after any DR event or process change
- Train team members on updated procedures

### 9.2 Tool Updates
- Regular updates to backup tools
- Testing with new Kubernetes/Dapr versions
- Compatibility verification