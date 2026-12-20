import boto3
import time

client = boto3.client('ec2')

#  creating a vpc 

vpc = client.create_vpc(CidrBlock='10.0.0.0/16')
vpc_id = vpc['Vpc']['VpcId']   # Var to store vpc id so that we can use it later in code 

client.modify_vpc_attribute(VpcId=vpc_id, EnableDnsSupport={'Value': True})
client.modify_vpc_attribute(VpcId=vpc_id, EnableDnsHostnames={'Value': True})

# Creating a internet gaṭeway 

igw = client.create_internet_gateway()
igw_id = igw['InternetGateway']['InternetGatewayId']   # var to store internet gateway id

# Attaching the internet gateway to vpc

client.attach_internet_gateway(
    InternetGatewayId=igw_id,
    VpcId=vpc_id
)

# Creating subneṭs inside the vpc 

subnet1 = client.create_subnet(
    VpcId=vpc_id,
    CidrBlock='10.0.1.0/24',
    AvailabilityZone='ap-south-1a'
)

subnet2 = client.create_subnet(
    VpcId=vpc_id,
    CidrBlock='10.0.2.0/24',
    AvailabilityZone='ap-south-1b'
)

subnet1_id = subnet1['Subnet']['SubnetId']        # var to store subnet ID's 
subnet2_id = subnet2['Subnet']['SubnetId']

# Enable auto public IP on subnet
client.modify_subnet_attribute(
    SubnetId=subnet1_id,
    MapPublicIpOnLaunch={'Value': True}
)

client.modify_subnet_attribute(
    SubnetId=subnet2_id,
    MapPublicIpOnLaunch={'Value': True}
)

# Creating a route table

rt = client.create_route_table(VpcId=vpc_id)
rt_id = rt['RouteTable']['RouteTableId']   # store route table id in var

client.create_route(
    RouteTableId=rt_id,
    DestinationCidrBlock='0.0.0.0/0',
    GatewayId=igw_id
)

# Attaching route table to subnets

client.associate_route_table(RouteTableId=rt_id, SubnetId=subnet1_id)
client.associate_route_table(RouteTableId=rt_id, SubnetId=subnet2_id)


# Creating security group

sg = client.create_security_group(
    GroupName='web-sg',
    Description='Allow SSH and HTTP',
    VpcId=vpc_id
)

sg_id = sg['GroupId']

client.authorize_security_group_ingress(
    GroupId=sg_id,
    IpPermissions=[
        {
            'IpProtocol': 'tcp',
            'FromPort': 22,
            'ToPort': 22,
            'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
        },
        {
            'IpProtocol': 'tcp',
            'FromPort': 80,
            'ToPort': 80,
            'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
        }
    ]
)

# Creating EC2 instances

response = client.run_instances(
    ImageId='ami-02b8269d5e85954ef',
    InstanceType='t2.micro',
    KeyName='test-ec2-key',
    MinCount=2,
    MaxCount=2,
    SecurityGroupIds=[sg_id],
    SubnetId=subnet1_id,

    UserData="""#!/bin/bash
apt update -y
apt install apache2 -y
systemctl start apache2
systemctl enable apache2
echo "Hello from $(hostname)" > /var/www/html/index.html
""",

    TagSpecifications=[
        {
            'ResourceType': 'instance',
            'Tags': [{'Key': 'Role', 'Value': 'WebServer'}]
        }
    ]
)

instance_ids = []   # var to store instance ID

for i in response['Instances']:
    instance_ids.append(i['InstanceId'])   

print("Waiting for EC2...")         # waiting for instances to be provisioned
time.sleep(60)


# Creating a Alb & target group
 
client = boto3.client('elbv2')

# creating a target group first

tg = client.create_target_group(
    Name='web-target-group',
    Protocol='HTTP',
    Port=80,
    VpcId=vpc_id,
    HealthCheckPath='/'
)

tg_arn = tg['TargetGroups'][0]['TargetGroupArn']

# creating a ALB

alb = client.create_load_balancer(
    Name='web-alb',
    Subnets=[subnet1_id, subnet2_id],
    SecurityGroups=[sg_id],
    Scheme='internet-facing',
    Type='application'
)

alb_arn = alb['LoadBalancers'][0]['LoadBalancerArn'] # var to store alb arn
alb_dns = alb['LoadBalancers'][0]['DNSName']

print("ALB DNS:", alb_dns)


# Creating a listener 

client.create_listener(
    LoadBalancerArn=alb_arn,
    Protocol='HTTP',
    Port=80,
    DefaultActions=[{
        'Type': 'forward',
        'TargetGroupArn': tg_arn
    }]
)

# Lastly, registering instances

client.register_targets(
    TargetGroupArn=tg_arn,
    Targets=[{'Id': i} for i in instance_ids]
)

print("Done. Open in browser:")
print("http://" + alb_dns)
