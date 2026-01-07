cat > README.md << 'EOF'
# AWS EC2 Manager (boto3)

Python CLI tool to automate AWS EC2 operations using boto3.

## Features
- List instances (filters: state, tag Key=Value)
- Start/Stop instances by instance IDs
- Supports region selection and AWS profiles (default profile supported)
- Optional JSON output for pipelines

## Prerequisites
- Python 3.10+
- AWS CLI configured (`aws configure`) or an IAM role
- IAM permissions: ec2:DescribeInstances, ec2:StartInstances, ec2:StopInstances

## Install
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
