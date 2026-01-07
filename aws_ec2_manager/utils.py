from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Tuple

@dataclass(frozen=True)
class AwsCtx:
  profile: Optional[str]
  region: str

def parse_tag(tag: str) -> Tuple[str, str]:
  """
  Parse tag filter in Key=Value format.
  """
  if "=" not in tag:
    raise ValueError("Tag must be in Key=Value format, e.g. Env=Dev")
  k, v = tag.split("=", 1)
  k, v = k.strip(), v.strip()
  if not k or not v:
    raise ValueError("Tag must be in Key=Value format, e.g. Env=Dev")
  return k, v