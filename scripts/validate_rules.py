#!/usr/bin/env python3
"""
Proxyer Surge Rule-Set Linter & Validator.

Checks all *.list files in the repository root for:
  1. Valid Surge rule types & basic syntax (no spaces near commas, valid domains/CIDRs/ASNs)
  2. Mandatory `no-resolve` on IP-CIDR, IP-CIDR6, and IP-ASN rules
  3. Intra-file exact duplicates & domain/suffix subsumption (e.g., sub.example.com under example.com)
  4. Intra-file IP CIDR overlaps
  5. Cross-file exact duplicates, unexpected suffix subsumptions, and ASN/CIDR overlaps

Exit code:
  0 - All checks passed
  1 - Errors found (syntax errors, duplicates, invalid CIDRs, missing no-resolve, unexpected conflicts)
"""

from __future__ import annotations

import argparse
import collections
import glob
import ipaddress
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

VALID_RULE_TYPES = {
    "DOMAIN",
    "DOMAIN-SUFFIX",
    "DOMAIN-KEYWORD",
    "DOMAIN-WILDCARD",
    "DOMAIN-SET",
    "IP-CIDR",
    "IP-CIDR6",
    "IP-ASN",
    "USER-AGENT",
    "URL-REGEX",
    "PROCESS-NAME",
    "DEST-PORT",
    "SRC-IP",
    "IN-PORT",
    "PROTOCOL",
    "GEOIP",
}

DOMAIN_RE = re.compile(
    r"^[a-z0-9]([a-z0-9\-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9\-]*[a-z0-9])?)*$"
)

# Intentional shared auth/telemetry rules across independent AI rule-sets
ALLOWED_CROSS_FILE_EXACT = {
    "domain-suffix,auth0.com",
    "domain,api-iam.intercom.io",
    "domain,widget.intercom.io",
    "domain,js.intercomcdn.com",
    "domain,featuregates.org",
    "domain,prodregistryv2.org",
}

# Intentional cross-file parent/child overrides that depend on rule order in Surge.conf
# Format: (child_rule_value, child_file, parent_suffix, parent_file)
ALLOWED_CROSS_FILE_SUBSUMPTION = {
    # Specific endpoints routed to brand/service lists placed ABOVE generic CDN / China lists
    ("audio-ak-spotify-com.akamaized.net", "APP_SERVICE.list", "akamaized.net", "USA_SERVICE.list"),
    ("p16-tiktokcdn-com.akamaized.net", "TikTok.list", "akamaized.net", "USA_SERVICE.list"),
    ("statics-marketingsites-wcus-ms-com.akamaized.net", "Microsoft.list", "akamaized.net", "USA_SERVICE.list"),
    ("skypedata.akadns.net", "Microsoft.list", "akadns.net", "USA_SERVICE.list"),
    ("origin-a.akamaihd.net", "China.list", "akamaihd.net", "USA_SERVICE.list"),
    ("download.jetbrains.com", "China.list", "jetbrains.com", "APP_SERVICE.list"),
    ("speedtest.macpaw.com", "China.list", "macpaw.com", "APP_SERVICE.list"),
    ("venmo.s3.amazonaws.com", "PayPal.list", "amazonaws.com", "Amazon.list"),
    ("discordapp.page.link", "Discord.list", "page.link", "Google.list"),
    ("hammerandchisel.ssl.zendesk.com", "Discord.list", "zendesk.com", "USA_SERVICE.list"),
    ("discord-attachments-uploads-prd.storage.googleapis.com", "Discord.list", "googleapis.com", "Google.list"),
    ("chat.openai.com.cdn.cloudflare.net", "OpenAI.list", "cloudflare.net", "Cloudflare.list"),
    ("openaicom-api-bdcpf8c6d2e9atf6.z01.azurefd.net", "OpenAI.list", "azurefd.net", "Microsoft.list"),
    ("openaicomproductionae4b.blob.core.windows.net", "OpenAI.list", "windows.net", "Microsoft.list"),
    ("production-openaicom-storage.azureedge.net", "OpenAI.list", "azureedge.net", "Microsoft.list"),
    ("openaiapi-site.azureedge.net", "OpenAI.list", "azureedge.net", "Microsoft.list"),
    ("rum.browser-intake-datadoghq.com", "OpenAI.list", "datadoghq.com", "USA_SERVICE.list"),
    ("http-intake.logs.us5.datadoghq.com", "Anthropic.list", "datadoghq.com", "USA_SERVICE.list"),
    ("bag.itunes.apple.com", "AppleNews+.list", "itunes.apple.com", "USA_SERVICE.list"),
    ("fpinit.itunes.apple.com", "AppleNews+.list", "itunes.apple.com", "USA_SERVICE.list"),
    # Brand-specific *.cn endpoints intentionally routed with brand rule-sets placed above China.list
    ("google.cn", "Google.list", "cn", "China.list"),
    ("googleapis.cn", "Google.list", "cn", "China.list"),
    ("gstatic.cn", "Google.list", "cn", "China.list"),
    ("ggpht.cn", "Google.list", "cn", "China.list"),
    ("musemuse.cn", "TikTok.list", "cn", "China.list"),
    ("samsung.com.cn", "Samsung.list", "cn", "China.list"),
    ("secb2b.com.cn", "Samsung.list", "cn", "China.list"),
    # Independent OpenAI/Anthropic telemetry/LiveKit hosts when AGI.list is placed after them
    ("chatgpt.livekit.cloud", "OpenAI.list", "livekit.cloud", "AGI.list"),
    ("turn.livekit.cloud", "OpenAI.list", "livekit.cloud", "AGI.list"),
    ("host.livekit.cloud", "OpenAI.list", "livekit.cloud", "AGI.list"),
    ("cdn.workos.com", "OpenAI.list", "workos.com", "AGI.list"),
    ("forwarder.workos.com", "OpenAI.list", "workos.com", "AGI.list"),
    ("frontend-apps-multi-region.workos.com", "OpenAI.list", "workos.com", "AGI.list"),
    ("setup.workos.com", "OpenAI.list", "workos.com", "AGI.list"),
    ("api-iam.intercom.io", "OpenAI.list", "intercom.io", "AGI.list"),
    ("api-iam.intercom.io", "Anthropic.list", "intercom.io", "AGI.list"),
    ("widget.intercom.io", "OpenAI.list", "intercom.io", "AGI.list"),
    ("widget.intercom.io", "Anthropic.list", "intercom.io", "AGI.list"),
    ("js.intercomcdn.com", "OpenAI.list", "intercomcdn.com", "AGI.list"),
    ("js.intercomcdn.com", "Anthropic.list", "intercomcdn.com", "AGI.list"),
    ("beyond.statsigapi.net", "Anthropic.list", "statsigapi.net", "AGI.list"),
    ("events.statsigapi.net", "OpenAI.list", "statsigapi.net", "AGI.list"),
    ("config.statsig.com", "OpenAI.list", "statsig.com", "AGI.list"),
    ("featureassets.org", "Anthropic.list", "featureassets.org", "AGI.list"),
    ("featuregates.org", "OpenAI.list", "featuregates.org", "AGI.list"),
    ("featuregates.org", "Anthropic.list", "featuregates.org", "AGI.list"),
    ("prodregistryv2.org", "OpenAI.list", "prodregistryv2.org", "AGI.list"),
    ("prodregistryv2.org", "Anthropic.list", "prodregistryv2.org", "AGI.list"),
    ("cdn.growthbook.io", "Anthropic.list", "growthbook.io", "AGI.list"),
    ("cdn.usefathom.com", "Anthropic.list", "usefathom.com", "AGI.list"),
    ("o1158394.ingest.us.sentry.io", "Anthropic.list", "sentry.io", "AGI.list"),
    ("o33249.ingest.sentry.io", "OpenAI.list", "sentry.io", "AGI.list"),
    ("o207216.ingest.sentry.io", "OpenAI.list", "sentry.io", "AGI.list"),
}


def validate_repo(base_dir: str, strict_subsumption: bool = True) -> int:
    files = sorted(glob.glob(os.path.join(base_dir, "*.list")))
    if not files:
        print(f"❌ No .list files found in {base_dir}")
        return 1

    errors: list[str] = []
    warnings: list[str] = []
    stats: list[tuple[str, int]] = []

    all_exact: dict[str, list[tuple[str, int]]] = collections.defaultdict(list)
    all_suffixes: dict[str, list[tuple[str, int]]] = collections.defaultdict(list)
    all_domains: dict[str, list[tuple[str, int]]] = collections.defaultdict(list)
    all_asns: dict[str, list[tuple[str, int]]] = collections.defaultdict(list)
    all_cidrs: list[tuple[str, int, ipaddress.IPv4Network | ipaddress.IPv6Network]] = []

    for fpath in files:
        fname = os.path.basename(fpath)
        with open(fpath, "r", encoding="utf-8") as fh:
            lines = fh.read().splitlines()

        seen_exact: dict[str, int] = {}
        suffixes: dict[str, int] = {}
        domains: dict[str, int] = {}
        cidrs4: list[tuple[int, ipaddress.IPv4Network]] = []
        cidrs6: list[tuple[int, ipaddress.IPv6Network]] = []
        rule_count = 0

        for idx, raw_line in enumerate(lines, 1):
            s = raw_line.strip()
            if not s or s.startswith("#"):
                continue
            rule_count += 1

            if ", " in s or " ," in s:
                errors.append(f"{fname}:L{idx} whitespace around comma: {s}")

            parts = [p.strip() for p in s.split(",")]
            rtype = parts[0]
            if rtype not in VALID_RULE_TYPES:
                errors.append(f"{fname}:L{idx} invalid/non-uppercase rule type: {s}")
                continue
            if len(parts) < 2 or not parts[1]:
                errors.append(f"{fname}:L{idx} missing rule value: {s}")
                continue

            val = parts[1]
            norm_line = s.lower()

            # Allow case-sensitive PROCESS-NAME (e.g. Cursor vs cursor)
            if rtype != "PROCESS-NAME":
                if norm_line in seen_exact:
                    errors.append(
                        f"{fname}:L{idx} duplicate rule (same as L{seen_exact[norm_line]}): {s}"
                    )
                seen_exact[norm_line] = idx
            all_exact[norm_line].append((fname, idx))

            if rtype == "DOMAIN-SUFFIX":
                vlow = val.lower()
                if val != vlow:
                    errors.append(f"{fname}:L{idx} uppercase domain: {s}")
                if not DOMAIN_RE.match(vlow):
                    errors.append(f"{fname}:L{idx} invalid DOMAIN-SUFFIX syntax: {s}")
                suffixes[vlow] = idx
                all_suffixes[vlow].append((fname, idx))
            elif rtype == "DOMAIN":
                vlow = val.lower()
                if val != vlow:
                    errors.append(f"{fname}:L{idx} uppercase domain: {s}")
                if "." not in vlow or not DOMAIN_RE.match(vlow):
                    errors.append(f"{fname}:L{idx} invalid DOMAIN syntax: {s}")
                domains[vlow] = idx
                all_domains[vlow].append((fname, idx))
            elif rtype == "IP-CIDR":
                try:
                    net = ipaddress.IPv4Network(val, strict=True)
                    cidrs4.append((idx, net))
                    all_cidrs.append((fname, idx, net))
                except ValueError as exc:
                    errors.append(f"{fname}:L{idx} invalid IPv4 CIDR ({exc}): {s}")
                if "no-resolve" not in parts[2:]:
                    errors.append(f"{fname}:L{idx} IP-CIDR missing no-resolve: {s}")
            elif rtype == "IP-CIDR6":
                try:
                    net = ipaddress.IPv6Network(val, strict=True)
                    cidrs6.append((idx, net))
                    all_cidrs.append((fname, idx, net))
                except ValueError as exc:
                    errors.append(f"{fname}:L{idx} invalid IPv6 CIDR ({exc}): {s}")
                if "no-resolve" not in parts[2:]:
                    errors.append(f"{fname}:L{idx} IP-CIDR6 missing no-resolve: {s}")
            elif rtype == "IP-ASN":
                if not val.isdigit():
                    errors.append(f"{fname}:L{idx} invalid ASN number: {s}")
                all_asns[val].append((fname, idx))
                if "no-resolve" not in parts[2:]:
                    errors.append(f"{fname}:L{idx} IP-ASN missing no-resolve: {s}")

        # Intra-file suffix subsumption
        for suf, idx in suffixes.items():
            labels = suf.split(".")
            for i in range(1, len(labels)):
                parent = ".".join(labels[i:])
                if parent in suffixes:
                    msg = f"{fname}:L{idx} DOMAIN-SUFFIX,{suf} subsumed by L{suffixes[parent]} DOMAIN-SUFFIX,{parent}"
                    (errors if strict_subsumption else warnings).append(msg)
                    break

        for dom, idx in domains.items():
            labels = dom.split(".")
            for i in range(0, len(labels)):
                parent = ".".join(labels[i:])
                if parent in suffixes:
                    msg = f"{fname}:L{idx} DOMAIN,{dom} subsumed by L{suffixes[parent]} DOMAIN-SUFFIX,{parent}"
                    (errors if strict_subsumption else warnings).append(msg)
                    break

        # Intra-file CIDR overlap
        for group in (cidrs4, cidrs6):
            for i in range(len(group)):
                for j in range(i + 1, len(group)):
                    if group[i][1].overlaps(group[j][1]):
                        errors.append(
                            f"{fname}:L{group[i][0]} ({group[i][1]}) overlaps L{group[j][0]} ({group[j][1]})"
                        )

        stats.append((fname, rule_count))

    # Cross-file exact duplicates
    for norm_line, locs in sorted(all_exact.items()):
        fset = sorted({f for f, _ in locs})
        if len(fset) > 1 and norm_line not in ALLOWED_CROSS_FILE_EXACT:
            errors.append(f"Cross-file duplicate: {norm_line} -> {fset}")

    # Cross-file suffix/domain subsumption
    for suf, entries in sorted(all_suffixes.items()):
        labels = suf.split(".")
        for i in range(1, len(labels)):
            parent = ".".join(labels[i:])
            if parent in all_suffixes:
                for cfile, cidx in entries:
                    for pfile, pidx in all_suffixes[parent]:
                        if cfile != pfile and (suf, cfile, parent, pfile) not in ALLOWED_CROSS_FILE_SUBSUMPTION:
                            warnings.append(
                                f"Cross-file subsumption: {cfile}:L{cidx} SUFFIX,{suf} under {pfile}:L{pidx} SUFFIX,{parent}"
                            )
                break

    for dom, entries in sorted(all_domains.items()):
        labels = dom.split(".")
        for i in range(0, len(labels)):
            parent = ".".join(labels[i:])
            if parent in all_suffixes:
                for cfile, cidx in entries:
                    for pfile, pidx in all_suffixes[parent]:
                        if cfile != pfile and (dom, cfile, parent, pfile) not in ALLOWED_CROSS_FILE_SUBSUMPTION:
                            warnings.append(
                                f"Cross-file subsumption: {cfile}:L{cidx} DOMAIN,{dom} under {pfile}:L{pidx} SUFFIX,{parent}"
                            )
                break

    # Cross-file ASN & CIDR overlaps
    for asn, locs in sorted(all_asns.items()):
        fset = sorted({f for f, _ in locs})
        if len(fset) > 1:
            errors.append(f"Cross-file duplicate ASN {asn} -> {fset}")

    for i in range(len(all_cidrs)):
        for j in range(i + 1, len(all_cidrs)):
            f1, l1, n1 = all_cidrs[i]
            f2, l2, n2 = all_cidrs[j]
            if f1 != f2 and n1.version == n2.version and n1.overlaps(n2):
                errors.append(f"Cross-file CIDR overlap: {f1}:L{l1} ({n1}) vs {f2}:L{l2} ({n2})")

    total_rules = sum(c for _, c in stats)
    print(f"Validated {len(stats)} rule-set files ({total_rules} total rules):")
    for fname, cnt in stats:
        print(f"  - {fname:<20} {cnt:>4} rules")

    if warnings:
        print(f"\n⚠️  Warnings ({len(warnings)}):")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print(f"\n❌ Errors ({len(errors)}):")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("\n✅ All checks passed: 0 syntax errors, 0 duplicates, 0 intra-file redundancies, 0 unexpected conflicts.")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate Proxyer Surge .list rule-sets")
    parser.add_argument("--dir", default=REPO_ROOT, help="Directory containing .list files")
    parser.add_argument(
        "--allow-subsumption",
        action="store_true",
        help="Downgrade intra-file suffix subsumption from error to warning",
    )
    args = parser.parse_args()
    sys.exit(validate_repo(args.dir, strict_subsumption=not args.allow_subsumption))


if __name__ == "__main__":
    main()
