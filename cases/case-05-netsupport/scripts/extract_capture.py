"""Ouvre l'archive de l'exercice dans le volume Docker et vérifie les empreintes.
Usage : ZIP_PASSWORD=... extract_capture.py dossier"""
import hashlib
import os
import pathlib
import sys
import zipfile

ZIP_SHA256 = "0094129842a61b175c9fd9d948c8f2f7d2f065de38226908c3cb5e8b4cfb7f71"
PCAP_SHA256 = "3dc470f5490ec15b4024c513e87c67e0b17caeae2a2ce3d83541be24ef407e61"
NAME = "2026-02-28-traffic-analysis-exercise.pcap"

folder = pathlib.Path(sys.argv[1])
archive = folder / f"{NAME}.zip"
if hashlib.sha256(archive.read_bytes()).hexdigest() != ZIP_SHA256:
    sys.exit("Archive différente de celle analysée : arrêt.")
with zipfile.ZipFile(archive) as z:
    data = z.read(NAME, pwd=os.environ["ZIP_PASSWORD"].encode())
if hashlib.sha256(data).hexdigest() != PCAP_SHA256:
    sys.exit("Capture différente de celle analysée : arrêt.")
(folder / NAME).write_bytes(data)
print("PASS : archive et capture conformes aux empreintes publiées")
