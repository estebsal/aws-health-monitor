#!/usr/bin/env python3
"""
AWS Service Health Monitor
"""
import json
import logging
import random
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from tabulate import tabulate

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AWSHealthMonitor:
    def __init__(self, region='us-east-1', use_mock_data=True):
        self.region = region
        self.use_mock_data = use_mock_data
        self.health_threshold = 80

    def _generate_mock_ec2_data(self):
        statuses = ['running', 'running', 'running', 'stopped', 'running']
        health_statuses = ['healthy', 'healthy', 'impaired', 'healthy', 'healthy']
        instances = []
        for i in range(5):
            instances.append({
                'InstanceId': f'i-{random.randint(100000, 999999):06d}',
                'InstanceType': random.choice(['t3.micro', 't3.small', 't3.medium']),
                'State': statuses[i],
                'HealthStatus': health_statuses[i],
                'LaunchTime': (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat(),
                'AvailabilityZone': f'{self.region}a'
            })
        return instances

    def _generate_mock_s3_data(self):
        buckets = []
        for i in range(3):
            accessible = i < 2
            buckets.append({
                'Name': f'my-app-bucket-{i+1}',
                'CreationDate': (datetime.now() - timedelta(days=random.randint(30, 365))).isoformat(),
                'Accessible': accessible,
                'SizeGB': round(random.uniform(0.5, 100.0), 2) if accessible else 0,
                'ObjectCount': random.randint(100, 10000) if accessible else 0
            })
        return buckets

    def check_ec2_instances(self):
        logger.info("Checking EC2 instances...")
        instances = self._generate_mock_ec2_data() if self.use_mock_data else []
        total = len(instances)
        running = sum(1 for i in instances if i['State'] == 'running')
        healthy = sum(1 for i in instances if i['HealthStatus'] == 'healthy')
        impaired = sum(1 for i in instances if i['HealthStatus'] == 'impaired')
        score = (healthy / total * 100) if total > 0 else 0
        return {
            'service': 'EC2', 'total_instances': total, 'running': running,
            'stopped': total - running, 'healthy': healthy, 'impaired': impaired,
            'health_score': round(score, 2),
            'status': 'HEALTHY' if score >= self.health_threshold else 'DEGRADED',
            'instances': instances
        }

    def check_s3_buckets(self):
        logger.info("Checking S3 buckets...")
        buckets = self._generate_mock_s3_data() if self.use_mock_data else []
        total = len(buckets)
        accessible = sum(1 for b in buckets if b['Accessible'])
        size = sum(b['SizeGB'] for b in buckets if b['Accessible'])
        score = (accessible / total * 100) if total > 0 else 0
        return {
            'service': 'S3', 'total_buckets': total, 'accessible': accessible,
            'inaccessible': total - accessible, 'total_size_gb': round(size, 2),
            'health_score': round(score, 2),
            'status': 'HEALTHY' if score >= self.health_threshold else 'DEGRADED',
            'buckets': buckets
        }

    def _calculate_overall_health(self, results):
        scores = [s['health_score'] for s in results['services'].values()]
        overall = sum(scores) / len(scores) if scores else 0
        if overall >= 90: status = 'EXCELLENT'
        elif overall >= 80: status = 'HEALTHY'
        elif overall >= 60: status = 'DEGRADED'
        else: status = 'CRITICAL'
        return round(overall, 2), status

    def generate_report(self, results):
        lines = ["", "="*70, "AWS HEALTH MONITORING REPORT", "="*70]
        lines.append(f"Timestamp: {results['timestamp']}")
        lines.append(f"Region: {results['region']}")
        lines.append(f"Overall Health Score: {results['overall_health_score']}%")
        lines.append(f"Overall Status: {results['overall_status']}")
        lines.append("="*70)

        if 'EC2' in results['services']:
            ec2 = results['services']['EC2']
            lines.extend(["", "EC2 INSTANCES", "-"*70])
            data = [['Total', ec2['total_instances']], ['Running', ec2['running']],
                    ['Stopped', ec2['stopped']], ['Healthy', ec2['healthy']],
                    ['Impaired', ec2['impaired']], ['Score', f"{ec2['health_score']}%"],
                    ['Status', ec2['status']]]
            lines.append(tabulate(data, tablefmt='grid'))

            if ec2['instances']:
                lines.extend(["", "Instance Details:"])
                table = [[i['InstanceId'], i['InstanceType'], i['State'],
                         i['HealthStatus'], i['AvailabilityZone']] for i in ec2['instances']]
                lines.append(tabulate(table, headers=['ID', 'Type', 'State', 'Health', 'AZ'], tablefmt='grid'))

        if 'S3' in results['services']:
            s3 = results['services']['S3']
            lines.extend(["", "S3 BUCKETS", "-"*70])
            data = [['Total', s3['total_buckets']], ['Accessible', s3['accessible']],
                    ['Inaccessible', s3['inaccessible']], ['Size (GB)', s3['total_size_gb']],
                    ['Score', f"{s3['health_score']}%"], ['Status', s3['status']]]
            lines.append(tabulate(data, tablefmt='grid'))

            if s3['buckets']:
                lines.extend(["", "Bucket Details:"])
                table = [[b['Name'], 'Yes' if b['Accessible'] else 'No',
                         b['SizeGB'] if b['Accessible'] else 'N/A',
                         b['ObjectCount'] if b['Accessible'] else 'N/A'] for b in s3['buckets']]
                lines.append(tabulate(table, headers=['Name', 'Accessible', 'Size (GB)', 'Objects'], tablefmt='grid'))

        alerts = results.get('alerts', [])
        if alerts:
            lines.extend(["", "ALERTS", "-"*70])
            lines.extend([f"- {a}" for a in alerts])

        lines.extend(["", "="*70, "End of Report", "="*70])
        return "".join(lines)

    def _generate_alerts(self, results):
        alerts = []
        if 'EC2' in results['services']:
            ec2 = results['services']['EC2']
            if ec2['impaired'] > 0:
                alerts.append(f"EC2: {ec2['impaired']} instance(s) impaired")
            if ec2['health_score'] < self.health_threshold:
                alerts.append("EC2: Health score below threshold")
        if 'S3' in results['services']:
            s3 = results['services']['S3']
            if s3['inaccessible'] > 0:
                alerts.append(f"S3: {s3['inaccessible']} bucket(s) inaccessible")
            if s3['health_score'] < self.health_threshold:
                alerts.append("S3: Health score below threshold")
        if results['overall_health_score'] < self.health_threshold:
            alerts.append(f"SYSTEM: Overall health is {results['overall_status']}")
        return alerts

    def run_health_check(self):
        logger.info("Starting AWS health check...")
        results = {'timestamp': datetime.now().isoformat(), 'region': self.region, 'services': {}}
        results['services']['EC2'] = self.check_ec2_instances()
        results['services']['S3'] = self.check_s3_buckets()
        score, status = self._calculate_overall_health(results)
        results['overall_health_score'] = score
        results['overall_status'] = status
        results['alerts'] = self._generate_alerts(results)
        logger.info(f"Health check completed. Status: {status}")
        return results

def main():
    print("AWS Service Health Monitor")
    print("="*70)
    monitor = AWSHealthMonitor(region='us-east-1', use_mock_data=True)
    results = monitor.run_health_check()
    print(monitor.generate_report(results))
    with open('health_report.json', 'w') as f:
        json.dump(results, f, indent=2)
    logger.info("Results saved to health_report.json")
    if results['alerts']:
        print(f"ALERT: {len(results['alerts'])} alert(s) detected")
    else:
        print("All systems healthy")

if __name__ == "__main__":
    main()
