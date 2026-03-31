AWS Service Health Monitor

A Python tool to monitor the health status of critical AWS services and generate automated reports.
Purpose

This tool helps Systems Development Engineers proactively monitor AWS infrastructure by:

    Checking EC2 instance status and health
    Monitoring S3 bucket accessibility
    Tracking CloudWatch metrics
    Generating automated health reports
    Alerting on potential issues

Use Case for Unified Communications

In a Unified Communications environment, services like Amazon Chime, Connect, and WorkSpaces depend on underlying AWS infrastructure. This monitor helps detect issues before they impact users.
Requirements

    Python 3.8+
    AWS credentials configured
    boto3 library

Installation

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

Usage

# Run basic health check
python health_monitor.py

# Specify region
python health_monitor.py --region us-west-2

Output

The tool generates:

    Console output with health status
    JSON report file (health_report.json)
    Alerts for critical issues

Technical Decisions

    boto3: Official AWS SDK for Python, provides reliable access to AWS services
    Logging: Structured logging for debugging and audit trails
    JSON output: Machine-readable format for integration with other tools
    Modular design: Easy to extend with additional service checks

Next Steps

    Implement EC2 health checks
    Implement S3 health checks
    Add CloudWatch metrics monitoring
    Add email/SNS alerting
    Add scheduling capabilities

Author

Esteban Torres Salazar - Systems Development Engineer Candidate