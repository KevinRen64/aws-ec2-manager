from __future__ import annotations
from typing import Any, Dict, List, Optional, Tuple
import boto3
from botocore.exceptions import ClientError, NoCredentialsError, ProfileNotFound

def _session(profile: Optional[str]) -> boto3.session.Session:
  if profile:
    return boto3.session.Session(profile_name=profile)
  return boto3.session.Session()

def _ec2_client(profile: Optional[str], region: str):
  return _session(profile).client("ec2", region_name=region)

def build_filters(
    states: Optional[List[str]] = None,
    tag: Optional[Tuple[str, str]] = None
) -> List[Dict[str, Any]]:
    filters: List[Dict[str, Any]] = []
    if states:
       filters.append({"Name": "instance-state-name", "Values":states})
    if tag:
       k, v = tag
       filters.append({"Name": f"tag:{k}", "Values": [v]})
    return filters
       
def list_instances(
      profile: Optional[str],
      region: str,
      states: Optional[List[str]] = None,
      tag: Optional[Tuple[str, str]] = None
) -> List[Dict[str, Any]]:
   client = _ec2_client(profile, region)
   filters = build_filters(states=states, tag=tag)

   instances: List[Dict[str, Any]] = []
   paginator = client.get_paginator("describe_instances")

   try:
      for page in paginator.paginate(Filters=filters):
         for reservation in page.get("Reservations", []):
            for inst in reservation.get("Instances", []):
               instances.append(inst)
      return instances
   except (NoCredentialsError, ProfileNotFound) as e:
      raise RuntimeError(f"AWS credentials/profile error: {e}") from e
   except ClientError as e:
      raise RuntimeError(f"AWS API error: {e}") from e
   
def start_instances(profile: Optional[str], region: str, instance_ids: List[str], dry_run: bool) -> Dict[str, Any]:
   client = _ec2_client(profile, region)
   try:
      return client.start_instances(InstanceIds=instance_ids, DryRun=dry_run)
   except ClientError as e:
      code = e.response.get("Error", {}).get("Code", "")
      if dry_run and code == "DryRunOperation":
         return {"DryRun": True, "Message": "Dry run successful (permission OK)."}
      raise RuntimeError(f"AWS start_instances error: {e}") from e

def stop_instances(profile: Optional[str], region: str, instance_ids: List[str], dry_run: bool) -> Dict[str, Any]:
   client = _ec2_client(profile, region)
   try:
      return client.stop_instances(InstanceIds=instance_ids, DryRun=dry_run)
   except ClientError as e:
      code = e.response.get("Error", {}).get("Code", "")
      if dry_run and code == "DryRunOperation":
         return {"DryRun": True, "Message": "Dry run successful (permission OK)."}
      raise RuntimeError(f"AWS stop_instances error: {e}") from e
  
def get_tag_value(tags: Optional[List[Dict[str, str]]], key: str) -> Optional[str]:
    if not tags:
      return None
    for t in tags:
      if t.get("Key") == key:
         return t.get("Value")
    return None
   
def simplify_instance(inst: Dict[str, Any]) -> Dict[str, Any]:
   return {
      "InstanceId": inst.get("InstanceId"),
      "State": (inst.get("State") or {}).get("Name"),
      "InstanceType": inst.get("InstanceType"),
      "AZ": (inst.get("Placement") or {}).get("AvailabilityZone"),
      "Name": get_tag_value(inst.get("Tags"), "Name"),
      "Env": get_tag_value(inst.get("Tags"), "Env"),
      "PrivateIp": inst.get("PrivateIpAddress"),
      "PublicIp": inst.get("PublicIpAddress"),
   }
   