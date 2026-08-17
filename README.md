# ClipUploader

Python-automaatio videoiden pakkaamiseen ja YouTube-lataukseen.

## Ongelma

Aiemmin Nvidia ShadowPlay sammuttaa Instant Replayn kun taustalla on DRM-suojattu sovellus. Peliklippien menettäminen on yllättävän yleistä.

## Ratkaisu

OBS Replay Buffer + Python-skripti + FFmpeg + YouTube Data API v3. Käyttäjä trimmaa klipin, loput hoituu automaattisesti.

## Stack

- Python (Watchdog)
- FFmpeg (H.264/AAC)
- YouTube Data API v3 (OAuth2)
- Windows Task Scheduler

## Linkit

- [Portfolio](https://eemilluodes.fi/projects/clipautomation)
