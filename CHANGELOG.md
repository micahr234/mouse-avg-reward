# Changelog

All notable changes to mouse-avg-reward are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- `AvgRewardWrapper`: Gymnasium wrapper that injects `info["avg_reward"]` using the episodic-to-continuing reward transform. Divides by max episode steps when `max_steps` is passed or `env.spec.max_episode_steps` is set; otherwise uses the numerator without division.

## [0.1.0] - 2026-07-07

Initial release.
