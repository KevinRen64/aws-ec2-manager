from __future__ import annotations
import argparse
import json
import logging
from typing import List, Optional

from . import __version__
from .utils import parse_tag
from . import ec2 as ec2mod

EXIT_OK = 0
EXIT_ERROR = 2

def build_parser() -> argparse.ArgumentParser:
  p = argparse.ArgumentParser(
    prog="aws-ec2-manager",
    description="Python CLI tool to automate AWS EC2 operations (list/start/stop) using boto3."
  )
  p.add_argument("--version", action="version", version=f"%(prog)s{__version__}")
  p.add_argument("--profile", default=None, help="AWS profile name (optional). Default uses AWS env/instance role/default profile.")
  p.add_argument("--region", default="ap-southeast-2", help="AWS region (default: ap-southeast-2).")
  p.add_argument("--json", action="store_true", help="Output JSON.")
  p.add_argument("--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"], default="INFO")

  sub = p.add_subparsers(dest="cmd",required=True)

  p_list = sub.add_parser("list", help="List EC2 instances.")
  p_list.add_argument("--state", action="append", help="Filter by state (repeatable): running/stopped/pending...")
  p_list.add_argument("--tag", default=None, help="Filter by tag Key=Value, e.g. Env=Dev")

  p_start = sub.add_parser("start", help="Start EC2 instances by instance IDs.")
  p_start.add_argument("instance_ids", nargs="+", help="Instance IDs to start.")
  p_start.add_argument("--dry-run", action="store_true", help="Dry run (permission check).")

  p_stop = sub.add_parser("stop", help="Stop EC2 instances by instance IDs.")
  p_stop.add_argument("instance_ids", nargs="+", help="Instance IDs to stop.")
  p_stop.add_argument("--dry-run", action="store_true", help="Dry run (permission check).")

  return p

def main(argv: Optional[List[str]] = None) -> int:
  args = build_parser().parse_args(argv)
  logging.basicConfig(level=getattr(logging, args.log_level), format="%(asctime)s %(levelname)s %(message)s")

  try:
    if args.cmd == "list":
      tag = parse_tag(args.tag) if args.tag else None
      instances = ec2mod.list_instances(
        profile=args.profile,
        region=args.region,
        states=args.state,
        tag=tag 
      )
      simplified = [ec2mod.simplify_instance(i) for i in instances]

      if args.json:
        print (json.dumps(simplified, indent=2, ensure_ascii=False))
      else:
        if not simplified:
          print("No instances found.")
        for s in simplified:
          print(
            f'{s["InstanceId"]}  {s["State"]:<8}  {s["InstanceType"]:<10}  {s.get("Name") or "-"}  '
            f'Env={s.get("Env") or "-"}  AZ={s.get("AZ") or "-"}  Private={s.get("PrivateIp") or "-"}  Public={s.get("PublicIp") or "-"}'
          )
      return EXIT_OK
  
    if args.cmd == "start":
      resp = ec2mod.start_instances(args.profile, args.region, args.instance_ids, dry_run=args.dry_run)
      print(json.dumps(resp, indent=2, ensure_ascii=False) if args.json else resp)
      return EXIT_OK

    if args.cmd == "stop":
      resp = ec2mod.stop_instances(args.profile, args.region, args.instance_ids, dry_run=args.dry_run)
      print(json.dumps(resp, indent=2, ensure_ascii=False) if args.json else resp)
      return EXIT_OK
    
    return EXIT_ERROR
  
  except Exception as e:
    logging.error(str(e))
    return EXIT_ERROR
  
if __name__ == "__main__":
  raise SystemExit(main())
