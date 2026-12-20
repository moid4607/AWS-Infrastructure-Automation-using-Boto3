# AWS Infrastructure Automation using Boto3

This project provisions a production-style AWS web infrastructure using Python and the boto3 SDK.

Instead of using Terraform or CloudFormation, this implementation interacts directly with AWS APIs to build deeper understanding of:

- VPC networking
- EC2 provisioning
- Load balancing
- Infrastructure automation
- High availability design

## Architecture Overview

![Architecture Diagram](./AWS_webap_infra.png)

### Traffic Flow

Internet → Internet Gateway → Application Load Balancer → Target Group → EC2 Instances

The Application Load Balancer spans two Availability Zones for high availability.


## Demo Video

Watch the infrastructure explanation and deployment walkthrough:

👉 Watch Demo : [https://drive.google.com/file/d/1wWMLYrmA_-vEB__4iJLU0v1-iZ3VRAeR/view?usp=drive_link]

## Infrastructure Created

### Networking

- Custom VPC (10.0.0.0/16)
- Internet Gateway attached
- Two public subnets across AZs
- Route table with internet access
- Auto public IP assignment enabled

### Compute

- Two Ubuntu EC2 instances (t2.micro)
- Apache installed automatically via user-data
- Simple hostname web page

### Load Balancing

- Application Load Balancer (internet-facing)
- Target group with health checks
- HTTP listener on port 80
- Instances registered automatically

### Security

- Security group allowing:
  - SSH (22)
  - HTTP (80)


### Using boto3 Instead of Terraform

**Pros**

- Direct AWS API understanding
- Fine-grained control
- Strong cloud fundamentals

**Cons**

- No built-in state management
- Not automatically idempotent
- More scripting overhead

Terraform would typically be preferred for production IaC.

## Requirements

- Python 3.x
- AWS account
- IAM credentials configured
- boto3 library installed

Install boto3:

```bash
pip install boto3
