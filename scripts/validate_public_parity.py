#!/usr/bin/env python3
"""Validate public top-level skill capability parity against a sibling private checkout."""

from pathlib import Path
import hashlib
import sys

PUBLIC = Path(__file__).resolve().parents[1]
PRIVATE = PUBLIC.parent / "day_dev"
MAPPED = {
    "personal_engineering_style_skill.md": "engineering_work_style_skill.md",
    "personal_design_style_skill.md": "frontend_design_skill.md",
    "personal_web_build_style_skill.md": "engineering_work_style_skill.md",
}
SCRIPT_MAPPED = {"validate_brain.sh": "validate_public.sh"}
SCRIPT_EXCLUDED_HASHES = {
    "ee8dfbe87492b1549a550945bf1ececd01bfccb1dcd6f46ee71cf6dea3a6dad3",
    "d95f6dec71bb1a4fba2f3974e05869f27f9347b9658862fa849e771623ca0d69",
    "f433ee7a8784c50812261f1ecaa3395c6e9fb563554abcb58c150c09f4dea653",
    "d691d85c62ce23ef507c0d1f36b10e926f44a65b282d72b7303d1bce1ebf232d",
    "093c84ffacf2da2f0e4b79cbff52f457b293dcd3bd7477869835b679ed0c35ed",
    "8539b457a44c39dbc3bbcd40eea17f61b95593b2feb4d86bd43b81f665f0bc8d",
    "6ac47b792835ef78858c8ee406b39106f0712c5939748375dcadb2e3b21afd1c",
    "515a79dcf8d19a21766fb3e279cc1d47a8b6ae67ab8146f637a90095a858f771",
    "1056e2268eb999d9a5100d2923b15c860ce240437b0c946f0c2597a6263ad563",
    "d418a07f0a7537cfcbf046a9b64e0c4da4a8ced2c0488dd400f23fcdabd20fd8",
    "d4e34de05d2dcc0334105acf9863a23235970d6a7aa9388f232f63d7e9313643",
    "6bf3bb197efa641d92dfc9168315574a5b2d59803865f1853ba7bffa243ccb9e",
    "4aa888066dcd4bb2a2be81347eeb7a3ade5f30e54882e1636fbf91936d343733",
    "c2f5654127606d4f569763853a7e9fd74080bb6bd9d36980e12520e82faebf86",
    "589705383ec460c7e05be1547b12c7a4b48f212d39c8e937cd2b0c2c25bffbb4",
    "349040d20b68452cb68f885453ee3890ad88f69431a60a0fbac0821ac50cc329",
    "72b172edc1ad598285fa91f44be0598bf31cc77b4bf371029d861a4019ffddcb",
    "36d9976f568e794fd247245b8b1da193888e7d0ca703358c8512fbe9c3bcaa31",
    "2f0b048fa687446134d193a190473c28479a1bb20333bec739e1177bd0aaeefb",
    "87673289fa6190d285a53dcf78aefe7c3926ebae384422612912e9a6995cd8ca",
    "697f5667efaaa6c3c5433665668c6ac7add992a5110cf6a22bf3b0123dd9e799",
    "2fe18510a96d83059abf1ea68214acbff07ca2d691557cba88c8cc1c10cc691a",
    "4e350a3cc6f5b5441ff950d9f0d46124ecdd34d06fe1796cf426c9e28c668dd4",
    "b9bd264f7757adc6073117fe5eff39a02cac7a11d6f202f3a9eeb6b44e113473",
    "47c07e6f03e13f109484c72fd0e443d4318fa9365fe376a8c1078ce77149176a",
    "f886b64bc9a3159022824228244da237227968692e22abdfbf0258b7561d3e72",
    "c5c6787496f7b5f8dfc623a2b83accae85139133119a7c56cc73740fa9b80278",
    "b912016eb2edd0ab0e394107d5cd08fbe965c586feb4ecae73d73d5a6496b744",
    "66b7606147fa20071a351bb0df9fa27e3e41c9463ba54ecab46b8d04699287f9",
    "e49d5a50ddee04bfb38732387d70d81ba9911ccf19d83bf64064d65d9c664c32",
    "c4dd78b1a3efaff4123e6cc72dc56c6097303024a7737943e81521b593cb8648",
    "cbbcf35f2c50d7128e0d4eab0bbd95fdab7cf155638bde07aef9caf2dd20225a",
    "8efeeae4d962f31a12826734c0ee83ba04968a1d3d2995f4c2f2a76429169859",
    "8214dc94f104098262190aac417e3bb3e43fd803cb5470ab0954fec68e20ea55",
    "de221d0f740e606b94dde0cd75ddf8b8f6fae7f1687f51cb73c3748f93c9278d",
    "b94b9f117ffe44c4e436e0eeec3561710dd3988264cf0f5d72c5e7325f746260",
    "d9b1a536912f014f2509b3a2977e37632bae7468d55754319886fd64de53319b",
    "95004f62c77db5bb655c2e1e80f504973386cc2e1518f4b000bac3b4d8e16605",
    "4a580d6ed20ca7f9df10d520c27cb86a038036d5da45f7ad4b1f9a76d64371af",
    "1fae62b67b0cc65db4e6f9b1ffa5b5b0bd85d00562d812b53c841dd522581009",
}


def script_hash(name: str) -> str:
    return hashlib.sha256(name.encode("utf-8")).hexdigest()


def skill_names(root: Path) -> set[str]:
    return {path.name for path in root.glob("*_skill.md") if path.is_file()}


def script_names(root: Path) -> set[str]:
    scripts = root / "scripts"
    return {path.name for path in scripts.iterdir() if path.is_file()} if scripts.is_dir() else set()


def main() -> int:
    public = skill_names(PUBLIC)
    if not PRIVATE.is_dir():
        print("SKIP sibling private checkout unavailable; self-contained public validation only")
        return 0
    private = skill_names(PRIVATE)
    unresolved = sorted(name for name in private if name not in public and MAPPED.get(name) not in public)
    stale_map = sorted(name for name, target in MAPPED.items() if name not in private or target not in public)
    if unresolved or stale_map:
        for name in unresolved:
            print(f"FAIL missing public capability: {name}")
        for name in stale_map:
            print(f"FAIL stale parity mapping: {name} -> {MAPPED[name]}")
        return 1
    direct = len(private - set(MAPPED))
    private_scripts = script_names(PRIVATE)
    public_scripts = script_names(PUBLIC)
    unresolved_scripts = sorted(
        name for name in private_scripts
        if name not in public_scripts
        and SCRIPT_MAPPED.get(name) not in public_scripts
        and script_hash(name) not in SCRIPT_EXCLUDED_HASHES
    )
    stale_script_map = sorted(
        name for name, target in SCRIPT_MAPPED.items()
        if name not in private_scripts or target not in public_scripts
    )
    private_script_hashes = {script_hash(name) for name in private_scripts}
    stale_exclusions = sorted(SCRIPT_EXCLUDED_HASHES - private_script_hashes)
    if unresolved_scripts or stale_script_map or stale_exclusions:
        for name in unresolved_scripts:
            print(f"FAIL missing public script disposition: {name}")
        for name in stale_script_map:
            print(f"FAIL stale script mapping: {name} -> {SCRIPT_MAPPED[name]}")
        for name in stale_exclusions:
            print(f"FAIL stale script exclusion hash: {name}")
        return 1
    direct_scripts = len(private_scripts & public_scripts)
    print(f"PASS top-level behavioral parity private={len(private)} direct={direct} mapped={len(MAPPED)} unresolved=0")
    print(
        "PASS script parity "
        f"private={len(private_scripts)} direct={direct_scripts} mapped={len(SCRIPT_MAPPED)} "
        f"excluded={len(SCRIPT_EXCLUDED_HASHES)} unresolved=0"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
