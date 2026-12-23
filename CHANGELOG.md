# CHANGELOG

<!-- version list -->

## v4.5.2 (2026-12-23)

### Bug Fixes

- Deliver confirmed findings that quote a repository path
  ([#656](https://github.com/liatrio-labs/claude-code-gauntlet/pull/656),
  [`2cf31ba`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2cf31ba901e4f4f31612c206c43d7c0f2b853f5d))

### Chores

- Frame the risk summary like the other context sections
  ([#653](https://github.com/liatrio-labs/claude-code-gauntlet/pull/653),
  [`bceee01`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/bceee010a17a7236fc95d442e0a5e1ca6a96f62e))

### Documentation

- Mark the project finished and publish what it found
  ([#654](https://github.com/liatrio-labs/claude-code-gauntlet/pull/654),
  [`f55923d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f55923d38540150e75bde373ad6c6e6fb3f65089))

- Publish what readers need to rerun the final test
  ([#655](https://github.com/liatrio-labs/claude-code-gauntlet/pull/655),
  [`75764c9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/75764c9d2a05a74d868779255fe9ef078b7e83f4))

### Refactoring

- Prepare reviews with the shared command
  ([#652](https://github.com/liatrio-labs/claude-code-gauntlet/pull/652),
  [`09aedd3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/09aedd3a50703ec8812f31042e668d5cdc5d75f3))


## v4.5.1 (2026-12-23)

### Bug Fixes

- **runner**: Let preparation see a linked output folder and refuse it
  ([#649](https://github.com/liatrio-labs/claude-code-gauntlet/pull/649),
  [`f577e56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f577e5635f9c7602fcc8cddc8d56380b413988aa))

### Chores

- **bench**: Close local sockets and shared settings to a review
  ([#651](https://github.com/liatrio-labs/claude-code-gauntlet/pull/651),
  [`d493f15`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d493f15d0045a10eddbae4357c8b4804cdaa401d))

- **runner**: Give replay the same guard against a planted link
  ([#649](https://github.com/liatrio-labs/claude-code-gauntlet/pull/649),
  [`f577e56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f577e5635f9c7602fcc8cddc8d56380b413988aa))

- **runner**: Keep a relative PATH entry from running the repository's programs
  ([#649](https://github.com/liatrio-labs/claude-code-gauntlet/pull/649),
  [`f577e56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f577e5635f9c7602fcc8cddc8d56380b413988aa))

- **runner**: Never write a review through a planted link
  ([#649](https://github.com/liatrio-labs/claude-code-gauntlet/pull/649),
  [`f577e56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f577e5635f9c7602fcc8cddc8d56380b413988aa))

- **runner**: Refuse a used folder before preparing, and stop scripts too
  ([#649](https://github.com/liatrio-labs/claude-code-gauntlet/pull/649),
  [`f577e56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f577e5635f9c7602fcc8cddc8d56380b413988aa))

- **runner**: Review a change with one terminal command
  ([#649](https://github.com/liatrio-labs/claude-code-gauntlet/pull/649),
  [`f577e56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f577e5635f9c7602fcc8cddc8d56380b413988aa))


## v4.5.0 (2026-12-23)

### Bug Fixes

- Check an output link that leads back into the checkout
  ([#648](https://github.com/liatrio-labs/claude-code-gauntlet/pull/648),
  [`fa02eb1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa02eb1bdf2093a760ba3206b02f6b830f0b72bb))

- Recognise a planted output link on Windows
  ([#648](https://github.com/liatrio-labs/claude-code-gauntlet/pull/648),
  [`fa02eb1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa02eb1bdf2093a760ba3206b02f6b830f0b72bb))

- Refuse any output link that sits inside the checkout
  ([#648](https://github.com/liatrio-labs/claude-code-gauntlet/pull/648),
  [`fa02eb1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa02eb1bdf2093a760ba3206b02f6b830f0b72bb))

- Tighten what the preparation command shows and refuses
  ([#648](https://github.com/liatrio-labs/claude-code-gauntlet/pull/648),
  [`fa02eb1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa02eb1bdf2093a760ba3206b02f6b830f0b72bb))

### Features

- Add one preparation command for every host
  ([#648](https://github.com/liatrio-labs/claude-code-gauntlet/pull/648),
  [`fa02eb1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa02eb1bdf2093a760ba3206b02f6b830f0b72bb))


## v4.4.3 (2026-12-22)

### Bug Fixes

- Broaden credential redaction in outbound text
  ([#650](https://github.com/liatrio-labs/claude-code-gauntlet/pull/650),
  [`0dda74b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0dda74b74e0a4967812b253a75e22cc348a04824))


## v4.4.2 (2026-12-22)

### Bug Fixes

- Block posting after a permanent model or credential failure
  ([#646](https://github.com/liatrio-labs/claude-code-gauntlet/pull/646),
  [`9ccdc88`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9ccdc8852d6ba41b01ec5e33f149f2185b45d1e3))

- Keep a review whose login recovered, and never swap in another file
  ([#646](https://github.com/liatrio-labs/claude-code-gauntlet/pull/646),
  [`9ccdc88`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9ccdc8852d6ba41b01ec5e33f149f2185b45d1e3))

### Chores

- **bench**: Add a web security bug set
  ([#645](https://github.com/liatrio-labs/claude-code-gauntlet/pull/645),
  [`4f61f5b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4f61f5bb69caf3b42551806a727b97976105a9e5))

- **bench**: Use the exact split and plain bug descriptions in the web set
  ([#645](https://github.com/liatrio-labs/claude-code-gauntlet/pull/645),
  [`4f61f5b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4f61f5bb69caf3b42551806a727b97976105a9e5))

- **runner**: Replay a record whose folder ends in a slash
  ([#647](https://github.com/liatrio-labs/claude-code-gauntlet/pull/647),
  [`ea37d2c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ea37d2c49dd03b86491b9eb396e122f3bcf510ef))

- **runner**: Run the pipeline's agents on Codex
  ([#647](https://github.com/liatrio-labs/claude-code-gauntlet/pull/647),
  [`ea37d2c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ea37d2c49dd03b86491b9eb396e122f3bcf510ef))

- **runner**: Take the shell from agents that need none, and stashes from all
  ([#647](https://github.com/liatrio-labs/claude-code-gauntlet/pull/647),
  [`ea37d2c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ea37d2c49dd03b86491b9eb396e122f3bcf510ef))

### Testing

- Expect the pipeline to refuse a review after a permanent failure
  ([#646](https://github.com/liatrio-labs/claude-code-gauntlet/pull/646),
  [`9ccdc88`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9ccdc8852d6ba41b01ec5e33f149f2185b45d1e3))


## v4.4.1 (2026-12-22)

### Bug Fixes

- Read GitHub pull requests through REST
  ([#644](https://github.com/liatrio-labs/claude-code-gauntlet/pull/644),
  [`4a22168`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4a22168d4e6a5515bc00ae64847de9271adae811))

- Send forge requests only to hosts the checkout knows
  ([#644](https://github.com/liatrio-labs/claude-code-gauntlet/pull/644),
  [`4a22168`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4a22168d4e6a5515bc00ae64847de9271adae811))


## v4.4.0 (2026-12-22)

### Bug Fixes

- Keep class-based hosts intact when recording a review
  ([#643](https://github.com/liatrio-labs/claude-code-gauntlet/pull/643),
  [`f039041`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f0390414592e095f6d3cab22425c7e2418e60ca7))

- **runner**: Refuse a partial record and keep a stopped review off disk
  ([#643](https://github.com/liatrio-labs/claude-code-gauntlet/pull/643),
  [`f039041`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f0390414592e095f6d3cab22425c7e2418e60ca7))

### Chores

- **runner**: Resend a rejected answer once and keep every save whole
  ([#643](https://github.com/liatrio-labs/claude-code-gauntlet/pull/643),
  [`f039041`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f0390414592e095f6d3cab22425c7e2418e60ca7))

- **runner**: Run and replay the review pipeline from a terminal
  ([#643](https://github.com/liatrio-labs/claude-code-gauntlet/pull/643),
  [`f039041`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f0390414592e095f6d3cab22425c7e2418e60ca7))

### Features

- Add a host interface that runs and replays the built pipeline
  ([#643](https://github.com/liatrio-labs/claude-code-gauntlet/pull/643),
  [`f039041`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f0390414592e095f6d3cab22425c7e2418e60ca7))

### Testing

- Check hosts against one contract and replay stored reviews
  ([#643](https://github.com/liatrio-labs/claude-code-gauntlet/pull/643),
  [`f039041`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f0390414592e095f6d3cab22425c7e2418e60ca7))


## v4.3.1 (2026-12-22)

### Bug Fixes

- Attach comments to the reviewed commit and redact more secret formats
  ([#641](https://github.com/liatrio-labs/claude-code-gauntlet/pull/641),
  [`d1d5d4e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d1d5d4efe7ea105067f09a0128690395bbb66fa5))


## v4.3.0 (2026-12-22)

### Bug Fixes

- Keep class-based hosts intact when recording a review
  ([#642](https://github.com/liatrio-labs/claude-code-gauntlet/pull/642),
  [`68411c9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68411c928019486755203dfa0da57fc772f32e6c))

### Chores

- **bench**: Add a security bug set built from SecPRBench
  ([#632](https://github.com/liatrio-labs/claude-code-gauntlet/pull/632),
  [`098de33`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/098de33da5001dca20dd3c80d957d7957f91be3c))

### Features

- Add a host interface that runs and replays the built pipeline
  ([#642](https://github.com/liatrio-labs/claude-code-gauntlet/pull/642),
  [`68411c9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68411c928019486755203dfa0da57fc772f32e6c))

### Refactoring

- Write down the pipeline's host interface and replay stored reviews
  ([#642](https://github.com/liatrio-labs/claude-code-gauntlet/pull/642),
  [`68411c9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68411c928019486755203dfa0da57fc772f32e6c))

### Testing

- Check hosts against one contract and replay stored reviews
  ([#642](https://github.com/liatrio-labs/claude-code-gauntlet/pull/642),
  [`68411c9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68411c928019486755203dfa0da57fc772f32e6c))


## v4.2.0 (2026-12-22)

### Bug Fixes

- Rank a replayed issue by its stored lead and resolve bare model aliases
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Check the pipeline a review ran when it uses a linked login
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Close the ways out of the review sandbox
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Give reviews a private temp folder the wait script knows
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Keep a confined review's temp folder where the pipeline looks
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Keep a review from replacing the login links
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Keep a shared Claude config whole when reviews run side by side
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Let a confined review read history its mirror lacks
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Open only loose files in the shared temp folder
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **pipeline**: Keep the gap hunter out of a light review
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **pipeline**: Never let light scope empty a reviewer list
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

### Chores

- **bench**: Add a second bug set, a built-in review baseline and comment grading
  ([#628](https://github.com/liatrio-labs/claude-code-gauntlet/pull/628),
  [`749545c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/749545c98caa07f2e1c282f50c9fd983b0dcb144))

- **bench**: Score with GPT-6.2 Sol and cross-check with Opus 5.5
  ([#626](https://github.com/liatrio-labs/claude-code-gauntlet/pull/626),
  [`df0341c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/df0341c4866a25e0216e82510d702d9a45c4aacb))

### Features

- Hold the pipeline's per-model settings in one table
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Confine every review to its own files and tools
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Keep operator instructions and memory out of reviews
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Replay delivery rules against judged comments
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

- **bench**: Run reviews side by side, each on one named Claude login
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

### Refactoring

- Hold per-model pipeline settings in one table
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))

### Testing

- **bench**: Give the stand-in review environment a home folder
  ([#630](https://github.com/liatrio-labs/claude-code-gauntlet/pull/630),
  [`ccc657b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccc657b7a4d637faeda8ecf5ae0d2649de2fc304))


## v4.1.5 (2026-12-22)

### Bug Fixes

- Judge a group's severity by every member and tidy the review findings
  ([#627](https://github.com/liatrio-labs/claude-code-gauntlet/pull/627),
  [`a0184e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a0184e104dd90388b1e22b6bbda28e74c54a32c5))

- Keep the grouper's input unchanged and tolerate older score packets
  ([#627](https://github.com/liatrio-labs/claude-code-gauntlet/pull/627),
  [`a0184e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a0184e104dd90388b1e22b6bbda28e74c54a32c5))

- Rate confirmed failures medium or higher and rank agreed findings first
  ([#627](https://github.com/liatrio-labs/claude-code-gauntlet/pull/627),
  [`a0184e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a0184e104dd90388b1e22b6bbda28e74c54a32c5))

- Rate confirmed failures medium or higher and rank corroborated findings first
  ([#627](https://github.com/liatrio-labs/claude-code-gauntlet/pull/627),
  [`a0184e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a0184e104dd90388b1e22b6bbda28e74c54a32c5))

### Chores

- Point the next-issue skill at any open issue
  ([#614](https://github.com/liatrio-labs/claude-code-gauntlet/pull/614),
  [`c9f3c3e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c9f3c3eef314af06909164cb97a5fa48119eb24b))

- **deps**: Bump the actions group across 1 directory with 5 updates
  ([#613](https://github.com/liatrio-labs/claude-code-gauntlet/pull/613),
  [`43dc7df`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/43dc7dfec74d27e107ceccc436427e8a5660557b))

- **deps**: Bump the actions group across 1 directory with 5 updates
  ([#611](https://github.com/liatrio-labs/claude-code-gauntlet/pull/611),
  [`87ac0e3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/87ac0e388f0a5a5a8eb7a6e061acf9e2664fefdd))

### Documentation

- Add working rules to AGENTS.md
  ([#615](https://github.com/liatrio-labs/claude-code-gauntlet/pull/615),
  [`104758b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/104758b799c9dea20e26d69c47646948dafd26a5))


## v4.1.4 (2026-11-17)

### Bug Fixes

- **bench**: Build the pooled release as a checked record
  ([#608](https://github.com/liatrio-labs/claude-code-gauntlet/pull/608),
  [`6bcaa2b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6bcaa2bb754dd2ed415fc21cab9e9fe0a69ad2e0))

- **bench**: Generate every current-release fact and check the entry first
  ([#608](https://github.com/liatrio-labs/claude-code-gauntlet/pull/608),
  [`6bcaa2b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6bcaa2bb754dd2ed415fc21cab9e9fe0a69ad2e0))

### Chores

- **bench**: Publish results from one source; drop stale competitor anchors
  ([#608](https://github.com/liatrio-labs/claude-code-gauntlet/pull/608),
  [`6bcaa2b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6bcaa2bb754dd2ed415fc21cab9e9fe0a69ad2e0))


## v4.1.3 (2026-11-17)

### Bug Fixes

- Merge a shared finding's groups only when it would lead every one
  ([#607](https://github.com/liatrio-labs/claude-code-gauntlet/pull/607),
  [`6873a53`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6873a533d393e7a3c9e9943b06ef06e83d1a4fc4))


## v4.1.2 (2026-11-17)

### Bug Fixes

- Claim shared findings only for kept groups and keep severe leads
  ([#606](https://github.com/liatrio-labs/claude-code-gauntlet/pull/606),
  [`8bac9b8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bac9b8780c11312742358d7631e0c4144a01382))

- Keep the shared finding as lead of the group it merges
  ([#606](https://github.com/liatrio-labs/claude-code-gauntlet/pull/606),
  [`8bac9b8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bac9b8780c11312742358d7631e0c4144a01382))

- Merge a severe shared finding's groups instead of posting its defect twice
  ([#606](https://github.com/liatrio-labs/claude-code-gauntlet/pull/606),
  [`8bac9b8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bac9b8780c11312742358d7631e0c4144a01382))

- Post a multi-defect finding once by letting it join several groups
  ([#606](https://github.com/liatrio-labs/claude-code-gauntlet/pull/606),
  [`8bac9b8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bac9b8780c11312742358d7631e0c4144a01382))


## v4.1.1 (2026-11-17)

### Bug Fixes

- Print agent output schemas with spaced JSON separators
  ([#605](https://github.com/liatrio-labs/claude-code-gauntlet/pull/605),
  [`f3238a4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f3238a4ea204cde96aad70c9e1f5bde22b6b478a))

### Testing

- Pin spaced JSON in generated agent schemas
  ([#605](https://github.com/liatrio-labs/claude-code-gauntlet/pull/605),
  [`f3238a4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f3238a4ea204cde96aad70c9e1f5bde22b6b478a))


## v4.1.0 (2026-11-17)

### Bug Fixes

- Harden the directory package publish after review
  ([#603](https://github.com/liatrio-labs/claude-code-gauntlet/pull/603),
  [`be57020`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/be57020a9b018f5019f430b7e60216718cbf4e0c))

- Link a packaged release to its own tag, not main
  ([#603](https://github.com/liatrio-labs/claude-code-gauntlet/pull/603),
  [`be57020`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/be57020a9b018f5019f430b7e60216718cbf4e0c))

- Polish the directory publish after the second review
  ([#603](https://github.com/liatrio-labs/claude-code-gauntlet/pull/603),
  [`be57020`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/be57020a9b018f5019f430b7e60216718cbf4e0c))

- Publish only tags whose commit is on main
  ([#603](https://github.com/liatrio-labs/claude-code-gauntlet/pull/603),
  [`be57020`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/be57020a9b018f5019f430b7e60216718cbf4e0c))

### Features

- Give the plugin its directory icon
  ([#603](https://github.com/liatrio-labs/claude-code-gauntlet/pull/603),
  [`be57020`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/be57020a9b018f5019f430b7e60216718cbf4e0c))

- Publish a slim plugin package for the Claude directory
  ([#603](https://github.com/liatrio-labs/claude-code-gauntlet/pull/603),
  [`be57020`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/be57020a9b018f5019f430b7e60216718cbf4e0c))

### Refactoring

- Pass the subprocess environment by keyword
  ([#603](https://github.com/liatrio-labs/claude-code-gauntlet/pull/603),
  [`be57020`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/be57020a9b018f5019f430b7e60216718cbf4e0c))


## v4.0.2 (2026-11-17)

### Bug Fixes

- Describe the skill without telling Claude to prefer it over other skills
  ([#604](https://github.com/liatrio-labs/claude-code-gauntlet/pull/604),
  [`5cf44a7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5cf44a78ad39aa65aa4e830d6afe05abee54078c))

### Documentation

- Address the gauntlet review of the README pitch
  ([#602](https://github.com/liatrio-labs/claude-code-gauntlet/pull/602),
  [`c849b0f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c849b0ff626f9d429a370f79a330ca02c9c43dde))

- Open the README with what Code Gauntlet does and why to install it
  ([#602](https://github.com/liatrio-labs/claude-code-gauntlet/pull/602),
  [`c849b0f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c849b0ff626f9d429a370f79a330ca02c9c43dde))


## v4.0.1 (2026-11-16)

### Bug Fixes

- Correct the README, diagrams and public docs against v4
  ([#599](https://github.com/liatrio-labs/claude-code-gauntlet/pull/599),
  [`8086af6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8086af60129578fd9808d05204d5aaaf9dd793f8))

### Documentation

- Address the gauntlet review of the v4 README pass
  ([#598](https://github.com/liatrio-labs/claude-code-gauntlet/pull/598),
  [`330470c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/330470c2a2884f515b6143548f09d19cc4f164ac))

- Address the second audit and the gauntlet review of the README
  ([#599](https://github.com/liatrio-labs/claude-code-gauntlet/pull/599),
  [`8086af6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8086af60129578fd9808d05204d5aaaf9dd793f8))

- Bring the README and diagrams up to the v4 design
  ([#598](https://github.com/liatrio-labs/claude-code-gauntlet/pull/598),
  [`330470c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/330470c2a2884f515b6143548f09d19cc4f164ac))

- List the gap hunter in the README agent table
  ([#599](https://github.com/liatrio-labs/claude-code-gauntlet/pull/599),
  [`8086af6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8086af60129578fd9808d05204d5aaaf9dd793f8))

- Rewrite the README for v4 and publish its benchmark (#46)
  ([#585](https://github.com/liatrio-labs/claude-code-gauntlet/pull/585),
  [`f2abf95`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f2abf95bc079b9ba6037f43ae3fddd6691ccdad0))

- **bench**: Add the v4.0 release to the dashboard and measurement history (#46)
  ([#597](https://github.com/liatrio-labs/claude-code-gauntlet/pull/597),
  [`e852c61`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e852c612d37d29caea7bcb8937dee0686a8b0120))


## v4.0.0 (2026-11-16)

### Features

- Decide findings by typed verdicts, not a confidence score (#46)
  ([#590](https://github.com/liatrio-labs/claude-code-gauntlet/pull/590),
  [`ff8b5d1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ff8b5d1c00ae3e41746ff9893fb8c26af917c576))

### Breaking Changes

- `REVIEW.md` no longer accepts a configuration block. The `confidence_threshold`, severity
  threshold, `ignore` list and per-directory overrides are gone.


## v3.62.1 (2026-11-11)

### Bug Fixes

- Keep reviews alive through three executor and args faults (#46)
  ([#594](https://github.com/liatrio-labs/claude-code-gauntlet/pull/594),
  [`00abfed`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00abfedc9101565456197240b9125322d99e14c8))

### Documentation

- Document the Workflow allow rule for interactive sessions
  ([#593](https://github.com/liatrio-labs/claude-code-gauntlet/pull/593),
  [`3efd3de`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3efd3dec72ce448eb9950774da1ace48d087ec9b))


## v3.62.0 (2026-11-11)

### Features

- **bench**: Add --child-effort for the child orchestrator session (#46)
  ([#591](https://github.com/liatrio-labs/claude-code-gauntlet/pull/591),
  [`b4450e6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b4450e60598a67bd5157f1e9bdc75dd8d6aaeea3))


## v3.61.3 (2026-11-10)

### Bug Fixes

- Raise the headless comment cap and name the Workflow approval fix
  ([#586](https://github.com/liatrio-labs/claude-code-gauntlet/pull/586),
  [`c92e8ca`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c92e8ca51d2546827a184cc9b7e973d3213bd1ea))

- Raise the headless comment cap and name the Workflow approval fix (#46)
  ([#586](https://github.com/liatrio-labs/claude-code-gauntlet/pull/586),
  [`c92e8ca`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c92e8ca51d2546827a184cc9b7e973d3213bd1ea))

### Documentation

- Trim leftover reference guidance before v4 (#46)
  ([#584](https://github.com/liatrio-labs/claude-code-gauntlet/pull/584),
  [`90f7ced`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/90f7ced8bc236151ae5409cd391750e0a23906df))

### Testing

- Guard fixture defaults and workflow allow rules
  ([#586](https://github.com/liatrio-labs/claude-code-gauntlet/pull/586),
  [`c92e8ca`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c92e8ca51d2546827a184cc9b7e973d3213bd1ea))


## v3.61.2 (2026-11-09)

### Bug Fixes

- Bound per-record verify retries
  ([#582](https://github.com/liatrio-labs/claude-code-gauntlet/pull/582),
  [`d7877e8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d7877e8bdb3aa75a8a9a6acb2c112851ae7df13c))

- No third verify attempt and per-slice retry budget
  ([#582](https://github.com/liatrio-labs/claude-code-gauntlet/pull/582),
  [`d7877e8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d7877e8bdb3aa75a8a9a6acb2c112851ae7df13c))

- Retry garbled verify records one at a time, bounded per slice (#46)
  ([#582](https://github.com/liatrio-labs/claude-code-gauntlet/pull/582),
  [`d7877e8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d7877e8bdb3aa75a8a9a6acb2c112851ae7df13c))

- Shorter verify copies and one-at-a-time retry for unresolved records
  ([#582](https://github.com/liatrio-labs/claude-code-gauntlet/pull/582),
  [`d7877e8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d7877e8bdb3aa75a8a9a6acb2c112851ae7df13c))

### Chores

- **deps**: Bump the actions group across 1 directory with 4 updates
  ([#583](https://github.com/liatrio-labs/claude-code-gauntlet/pull/583),
  [`dcc120e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/dcc120edb26e0431388834cb0cde324c9c50b5e0))

### Documentation

- Describe the bounded verify retry contract
  ([#582](https://github.com/liatrio-labs/claude-code-gauntlet/pull/582),
  [`d7877e8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d7877e8bdb3aa75a8a9a6acb2c112851ae7df13c))


## v3.61.1 (2026-11-05)

### Bug Fixes

- Cap a single verify finding at 50,000 characters on every host
  ([#580](https://github.com/liatrio-labs/claude-code-gauntlet/pull/580),
  [`6653a1f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6653a1f540167fdf7fcff0d09e5af1a89cdf81eb))

- Keep evidence in the trace projection and derive fields from its readers
  ([#581](https://github.com/liatrio-labs/claude-code-gauntlet/pull/581),
  [`a44dbbc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a44dbbc3b642855c0e67fe8cf42f6a28e4dd4ebf))

- Keep the measurement trace under the workflow return budget
  ([#581](https://github.com/liatrio-labs/claude-code-gauntlet/pull/581),
  [`a44dbbc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a44dbbc3b642855c0e67fe8cf42f6a28e4dd4ebf))

- Keep the measurement trace under the workflow return budget (#46)
  ([#581](https://github.com/liatrio-labs/claude-code-gauntlet/pull/581),
  [`a44dbbc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a44dbbc3b642855c0e67fe8cf42f6a28e4dd4ebf))

- Keep verify slice tokens short so the executor copies them intact
  ([#580](https://github.com/liatrio-labs/claude-code-gauntlet/pull/580),
  [`6653a1f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6653a1f540167fdf7fcff0d09e5af1a89cdf81eb))

- Keep verify slice tokens short so the executor copies them intact (#46)
  ([#580](https://github.com/liatrio-labs/claude-code-gauntlet/pull/580),
  [`6653a1f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6653a1f540167fdf7fcff0d09e5af1a89cdf81eb))

- **bench**: Treat budget-dropped trace stages as unavailable, not as errors
  ([#581](https://github.com/liatrio-labs/claude-code-gauntlet/pull/581),
  [`a44dbbc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a44dbbc3b642855c0e67fe8cf42f6a28e4dd4ebf))


## v3.61.0 (2026-11-05)

### Bug Fixes

- A retry keeps the corrected assessment it asked for
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Address gauntlet findings ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Address review findings across the #566-#579 stack
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Admission follows the effective kind and validators get only applicable questions
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Admission never hides core findings and binds test claims to PR-owned tests
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Bench retries wait for a usage reset only after a limit failure
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Bounded layout lines and restored calibration in the prompt cuts
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Give demonstrated quality improvements a delivery path
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Keep GitLab prior-review detection and main's ranking and reruns
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Keep injection-eliminated prose out of persisted artifacts
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Keep sites out of discovery until confirmation exists
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Keep thresholds, intake traces and fail-closed admission in kind routing
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Missing admission assessments hold back the finding instead of skipping validation
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Normalize Windows drive-letter and mixed-separator paths the same way everywhere
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Restore test and type investigation breadth
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Validation completeness, post-filter admission and a lean validator prompt
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- **bench**: Judge a pair's shared start by the runs' recorded starts
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- **bench**: Keep surface order and confine surface source copies
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

### Documentation

- Keep one copy of the Composite A and B command blocks
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Sixth line pass; remove reference claims that contradict the code
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Third line pass on the skill references
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

### Features

- Apply design review rulings to lean discovery prompts
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Carry source-bound admission facts
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Deliver verified issue groups as one comment
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Derive finding kinds and routing from dimension rows
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Enforce evidence-backed admission before placement
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Lean discovery prompts that let reviewers investigate on their own
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- One final disposition decides every finding's delivery rights
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Promote validator-confirmed present defects and retry incomplete validation
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- **bench**: Replay stored delivery and capture its inputs on measured runs
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- **bench**: Report delivery burden and attribution in comparisons
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- **bench**: Trace disposition reasons and score body findings beside inline
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

### Refactoring

- Cut coverage advice and bound discovery context
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Drop a redundant symlink check in layout listing
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Drop always-true merge fallbacks and an implicit test concatenation
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Fifth line pass; one behavior_preserved definition for both quality agents
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Generator owns shared discovery guidance and drops restated enforcement
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Lean agent, skill and reference prompts (#46)
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Lean validator, challenger, summarizer, executor and writer prompts
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Line pass on the discovery prompts
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Line pass on the lean prompts and their references
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Second line pass; drop triage steps whose results reach no agent
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Strict lean pass over every prompt surface
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Third line pass on the rendered discovery prompts
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- **bench**: Surface replay child errors and share the measured return budget fallback
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

### Testing

- Keep the layout test portable to Windows
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- Pass the plugin root in POSIX form in the site-flow harness
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- **bench**: Cover multi-producer sole matches and name the coalescence helper
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- **bench**: Description eval fixture emits the dispose stage and disposition
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))

- **bench**: Replay fixture carries the required present-defect assessment
  ([#579](https://github.com/liatrio-labs/claude-code-gauntlet/pull/579),
  [`a052c36`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a052c366c624de5a41aa7047df73d4341cb20037))


## v3.60.0 (2026-11-05)

### Bug Fixes

- A retry keeps the corrected assessment it asked for
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Address gauntlet findings ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Admission follows the effective kind and validators get only applicable questions
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Admission never hides core findings and binds test claims to PR-owned tests
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Bench retries wait for a usage reset only after a limit failure
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Bounded layout lines and restored calibration in the prompt cuts
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Give demonstrated quality improvements a delivery path
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Keep GitLab prior-review detection and main's ranking and reruns
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Keep injection-eliminated prose out of persisted artifacts
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Keep sites out of discovery until confirmation exists
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Keep thresholds, intake traces and fail-closed admission in kind routing
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Missing admission assessments hold back the finding instead of skipping validation
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Normalize Windows drive-letter and mixed-separator paths the same way everywhere
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Restore test and type investigation breadth
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Validation completeness, post-filter admission and a lean validator prompt
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- **bench**: Keep surface order and confine surface source copies
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

### Features

- Carry source-bound admission facts
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Deliver verified issue groups as one comment
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Derive finding kinds and routing from dimension rows
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Enforce evidence-backed admission before placement
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- One final disposition decides every finding's delivery rights
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Promote validator-confirmed present defects and retry incomplete validation
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- **bench**: Replay stored delivery and capture its inputs on measured runs
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- **bench**: Report delivery burden and attribution in comparisons
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- **bench**: Trace disposition reasons and score body findings beside inline
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

### Refactoring

- Cut coverage advice and bound discovery context
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Cut coverage advice and bound discovery context (#46)
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Drop a redundant symlink check in layout listing
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- **bench**: Surface replay child errors and share the measured return budget fallback
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

### Testing

- Keep the layout test portable to Windows
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- Pass the plugin root in POSIX form in the site-flow harness
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- **bench**: Cover multi-producer sole matches and name the coalescence helper
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- **bench**: Description eval fixture emits the dispose stage and disposition
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))

- **bench**: Replay fixture carries the required present-defect assessment
  ([#569](https://github.com/liatrio-labs/claude-code-gauntlet/pull/569),
  [`ab031f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ab031f1597411cb8acc3a9509268a87681fcfb1b))


## v3.59.0 (2026-11-05)

### Bug Fixes

- A retry keeps the corrected assessment it asked for
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Address gauntlet findings ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Admission follows the effective kind and validators get only applicable questions
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Admission never hides core findings and binds test claims to PR-owned tests
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Give demonstrated quality improvements a delivery path
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Keep GitLab prior-review detection and main's ranking and reruns
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Keep injection-eliminated prose out of persisted artifacts
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Keep sites out of discovery until confirmation exists
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Keep thresholds, intake traces and fail-closed admission in kind routing
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Missing admission assessments hold back the finding instead of skipping validation
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Normalize Windows drive-letter and mixed-separator paths the same way everywhere
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Validation completeness, post-filter admission and a lean validator prompt
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- **bench**: Keep surface order and confine surface source copies
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

### Chores

- Carry main's release bump into the stack
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

### Features

- Carry source-bound admission facts
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Deliver verified issue groups as one comment
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Derive finding kinds and routing from dimension rows
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Enforce evidence-backed admission before placement
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Enforce evidence-backed admission before placement (#46)
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- One final disposition decides every finding's delivery rights
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- Promote validator-confirmed present defects and retry incomplete validation
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- **bench**: Replay stored delivery and capture its inputs on measured runs
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- **bench**: Report delivery burden and attribution in comparisons
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- **bench**: Trace disposition reasons and score body findings beside inline
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

### Refactoring

- **bench**: Surface replay child errors and share the measured return budget fallback
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

### Testing

- Pass the plugin root in POSIX form in the site-flow harness
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- **bench**: Cover multi-producer sole matches and name the coalescence helper
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))

- **bench**: Description eval fixture emits the dispose stage and disposition
  ([#568](https://github.com/liatrio-labs/claude-code-gauntlet/pull/568),
  [`46604ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46604ea16dc6123531df8cc19d7309990ad85a94))


## v3.58.0 (2026-11-05)

### Bug Fixes

- Address gauntlet findings ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- Give demonstrated quality improvements a delivery path
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- Keep GitLab prior-review detection and main's ranking and reruns
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- Keep injection-eliminated prose out of persisted artifacts
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- Keep sites out of discovery until confirmation exists
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- Keep thresholds, intake traces and fail-closed admission in kind routing
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- Normalize Windows drive-letter and mixed-separator paths the same way everywhere
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- **bench**: Keep surface order and confine surface source copies
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

### Features

- Carry source-bound admission facts
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- Carry source-bound admission facts (#46)
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- Deliver verified issue groups as one comment
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- Derive finding kinds and routing from dimension rows
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- One final disposition decides every finding's delivery rights
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- **bench**: Replay stored delivery and capture its inputs on measured runs
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- **bench**: Report delivery burden and attribution in comparisons
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- **bench**: Trace disposition reasons and score body findings beside inline
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

### Refactoring

- **bench**: Surface replay child errors and share the measured return budget fallback
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

### Testing

- Pass the plugin root in POSIX form in the site-flow harness
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- **bench**: Cover multi-producer sole matches and name the coalescence helper
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))

- **bench**: Description eval fixture emits the dispose stage and disposition
  ([#567](https://github.com/liatrio-labs/claude-code-gauntlet/pull/567),
  [`3770bd9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3770bd9e75e3bbd55d377b96ceebd768fff54a4c))


## v3.57.0 (2026-11-05)

### Bug Fixes

- Address gauntlet findings ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- Give demonstrated quality improvements a delivery path
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- Keep GitLab prior-review detection and main's ranking and reruns
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- Keep injection-eliminated prose out of persisted artifacts
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- Keep sites out of discovery until confirmation exists
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- Keep thresholds, intake traces and fail-closed admission in kind routing
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- Normalize Windows drive-letter and mixed-separator paths the same way everywhere
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- **bench**: Keep surface order and confine surface source copies
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

### Features

- Deliver verified issue groups as one comment
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- Derive finding kinds and routing from dimension rows
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- Derive finding kinds and routing from dimension rows (#46)
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- One final disposition decides every finding's delivery rights
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- **bench**: Replay stored delivery and capture its inputs on measured runs
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- **bench**: Report delivery burden and attribution in comparisons
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- **bench**: Trace disposition reasons and score body findings beside inline
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

### Refactoring

- **bench**: Surface replay child errors and share the measured return budget fallback
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

### Testing

- Pass the plugin root in POSIX form in the site-flow harness
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- **bench**: Cover multi-producer sole matches and name the coalescence helper
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))

- **bench**: Description eval fixture emits the dispose stage and disposition
  ([#566](https://github.com/liatrio-labs/claude-code-gauntlet/pull/566),
  [`37eba5d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/37eba5de52a8c87d3011a4ebd05fb1026b73e3f2))


## v3.56.0 (2026-10-30)

### Bug Fixes

- Keep GitLab prior-review detection and main's ranking and reruns
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- Keep injection-eliminated prose out of persisted artifacts
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- Keep sites out of discovery until confirmation exists
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- Normalize Windows drive-letter and mixed-separator paths the same way everywhere
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- **bench**: Keep surface order and confine surface source copies
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

### Features

- Deliver verified issue groups as one comment
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- Deliver verified issue groups as one comment (#46)
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- One final disposition decides every finding's delivery rights
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- **bench**: Replay stored delivery and capture its inputs on measured runs
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- **bench**: Report delivery burden and attribution in comparisons
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- **bench**: Trace disposition reasons and score body findings beside inline
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

### Refactoring

- **bench**: Surface replay child errors and share the measured return budget fallback
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

### Testing

- Pass the plugin root in POSIX form in the site-flow harness
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- **bench**: Cover multi-producer sole matches and name the coalescence helper
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))

- **bench**: Description eval fixture emits the dispose stage and disposition
  ([#564](https://github.com/liatrio-labs/claude-code-gauntlet/pull/564),
  [`2a0f772`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2a0f772ad960c1db2b2a79686da4ed618eb46bc1))


## v3.55.0 (2026-10-30)

### Bug Fixes

- Keep injection-eliminated prose out of persisted artifacts
  ([#563](https://github.com/liatrio-labs/claude-code-gauntlet/pull/563),
  [`3554f66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3554f662a54a02065e41061eb630ba43da818480))

- **bench**: Keep surface order and confine surface source copies
  ([#563](https://github.com/liatrio-labs/claude-code-gauntlet/pull/563),
  [`3554f66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3554f662a54a02065e41061eb630ba43da818480))

### Features

- One final disposition decides every finding's delivery rights
  ([#563](https://github.com/liatrio-labs/claude-code-gauntlet/pull/563),
  [`3554f66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3554f662a54a02065e41061eb630ba43da818480))

- One final disposition decides every finding's delivery rights (#46)
  ([#563](https://github.com/liatrio-labs/claude-code-gauntlet/pull/563),
  [`3554f66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3554f662a54a02065e41061eb630ba43da818480))

- **bench**: Replay stored delivery and capture its inputs on measured runs
  ([#563](https://github.com/liatrio-labs/claude-code-gauntlet/pull/563),
  [`3554f66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3554f662a54a02065e41061eb630ba43da818480))

- **bench**: Report delivery burden and attribution in comparisons
  ([#563](https://github.com/liatrio-labs/claude-code-gauntlet/pull/563),
  [`3554f66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3554f662a54a02065e41061eb630ba43da818480))

- **bench**: Trace disposition reasons and score body findings beside inline
  ([#563](https://github.com/liatrio-labs/claude-code-gauntlet/pull/563),
  [`3554f66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3554f662a54a02065e41061eb630ba43da818480))

### Refactoring

- **bench**: Surface replay child errors and share the measured return budget fallback
  ([#563](https://github.com/liatrio-labs/claude-code-gauntlet/pull/563),
  [`3554f66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3554f662a54a02065e41061eb630ba43da818480))

### Testing

- **bench**: Cover multi-producer sole matches and name the coalescence helper
  ([#563](https://github.com/liatrio-labs/claude-code-gauntlet/pull/563),
  [`3554f66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3554f662a54a02065e41061eb630ba43da818480))

- **bench**: Description eval fixture emits the dispose stage and disposition
  ([#563](https://github.com/liatrio-labs/claude-code-gauntlet/pull/563),
  [`3554f66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3554f662a54a02065e41061eb630ba43da818480))


## v3.54.1 (2026-10-30)

### Bug Fixes

- Refuse a bad description snapshot on stderr like other context refusals
  ([#565](https://github.com/liatrio-labs/claude-code-gauntlet/pull/565),
  [`5355080`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/53550807a98cb01eca83ac8fdefb9869c46a770f))

- Two follow-ups from the Wave 2 merges (#46)
  ([#565](https://github.com/liatrio-labs/claude-code-gauntlet/pull/565),
  [`5355080`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/53550807a98cb01eca83ac8fdefb9869c46a770f))

- **bench**: Read delivery evidence of runs linked in from another checkout
  ([#565](https://github.com/liatrio-labs/claude-code-gauntlet/pull/565),
  [`5355080`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/53550807a98cb01eca83ac8fdefb9869c46a770f))

### Testing

- **bench**: Drop an unmeasured frequency claim from a comment
  ([#565](https://github.com/liatrio-labs/claude-code-gauntlet/pull/565),
  [`5355080`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/53550807a98cb01eca83ac8fdefb9869c46a770f))


## v3.54.0 (2026-10-30)

### Bug Fixes

- **bench**: The clean description control no longer changes take()'s behaviour
  ([#550](https://github.com/liatrio-labs/claude-code-gauntlet/pull/550),
  [`c83cab6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c83cab62ffe18e705c0da6fee081f0556d779fee))

- **bench**: The description runner delegates to the run path and is covered
  ([#550](https://github.com/liatrio-labs/claude-code-gauntlet/pull/550),
  [`c83cab6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c83cab62ffe18e705c0da6fee081f0556d779fee))

### Chores

- **scripts**: Drop the orphaned single-sentence anchor and stale parser rows
  ([#550](https://github.com/liatrio-labs/claude-code-gauntlet/pull/550),
  [`c83cab6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c83cab62ffe18e705c0da6fee081f0556d779fee))

- **scripts**: Drop the orphaned single-sentence anchor and stale parser rows
  ([#549](https://github.com/liatrio-labs/claude-code-gauntlet/pull/549),
  [`9bde277`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9bde2773e09ee582d7255b2e3e0f6d5a55fa08d5))

### Features

- **agents**: Discovery content (#46 Wave 2b)
  ([#550](https://github.com/liatrio-labs/claude-code-gauntlet/pull/550),
  [`c83cab6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c83cab62ffe18e705c0da6fee081f0556d779fee))

- **agents**: Discovery content: no precision screening, beyond-diff exploration, PR description as
  unverified claims (#46 Wave 2b)
  ([#550](https://github.com/liatrio-labs/claude-code-gauntlet/pull/550),
  [`c83cab6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c83cab62ffe18e705c0da6fee081f0556d779fee))

### Refactoring

- **agents**: Agent-body hygiene and decontamination (#46 Wave 2a)
  ([#550](https://github.com/liatrio-labs/claude-code-gauntlet/pull/550),
  [`c83cab6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c83cab62ffe18e705c0da6fee081f0556d779fee))

- **agents**: Agent-body hygiene and decontamination (#46 Wave 2a)
  ([#549](https://github.com/liatrio-labs/claude-code-gauntlet/pull/549),
  [`9bde277`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9bde2773e09ee582d7255b2e3e0f6d5a55fa08d5))

- **agents**: Drop the two security sentences the leakage lens found benchmark-shaped
  ([#550](https://github.com/liatrio-labs/claude-code-gauntlet/pull/550),
  [`c83cab6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c83cab62ffe18e705c0da6fee081f0556d779fee))

- **agents**: Drop the two security sentences the leakage lens found benchmark-shaped
  ([#549](https://github.com/liatrio-labs/claude-code-gauntlet/pull/549),
  [`9bde277`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9bde2773e09ee582d7255b2e3e0f6d5a55fa08d5))

### Testing

- **bench**: Trim the description tests and drop two unused paths
  ([#550](https://github.com/liatrio-labs/claude-code-gauntlet/pull/550),
  [`c83cab6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c83cab62ffe18e705c0da6fee081f0556d779fee))


## v3.53.0 (2026-10-29)

### Bug Fixes

- **bench**: Keep surface order and confine surface source copies
  ([#562](https://github.com/liatrio-labs/claude-code-gauntlet/pull/562),
  [`f78f17b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f78f17bd015418e9baf9d6c853fbaacc286d50e3))

### Features

- **bench**: Replay stored delivery and capture its inputs on measured runs
  ([#562](https://github.com/liatrio-labs/claude-code-gauntlet/pull/562),
  [`f78f17b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f78f17bd015418e9baf9d6c853fbaacc286d50e3))

- **bench**: Report delivery burden and attribution in comparisons
  ([#562](https://github.com/liatrio-labs/claude-code-gauntlet/pull/562),
  [`f78f17b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f78f17bd015418e9baf9d6c853fbaacc286d50e3))

- **bench**: Report delivery burden and attribution in comparisons (#46)
  ([#562](https://github.com/liatrio-labs/claude-code-gauntlet/pull/562),
  [`f78f17b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f78f17bd015418e9baf9d6c853fbaacc286d50e3))

- **bench**: Trace disposition reasons and score body findings beside inline
  ([#562](https://github.com/liatrio-labs/claude-code-gauntlet/pull/562),
  [`f78f17b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f78f17bd015418e9baf9d6c853fbaacc286d50e3))

### Refactoring

- **bench**: Surface replay child errors and share the measured return budget fallback
  ([#562](https://github.com/liatrio-labs/claude-code-gauntlet/pull/562),
  [`f78f17b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f78f17bd015418e9baf9d6c853fbaacc286d50e3))

### Testing

- **bench**: Cover multi-producer sole matches and name the coalescence helper
  ([#562](https://github.com/liatrio-labs/claude-code-gauntlet/pull/562),
  [`f78f17b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f78f17bd015418e9baf9d6c853fbaacc286d50e3))


## v3.52.0 (2026-10-29)

### Bug Fixes

- **bench**: Keep surface order and confine surface source copies
  ([#561](https://github.com/liatrio-labs/claude-code-gauntlet/pull/561),
  [`14b4d33`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/14b4d33d1bc2e260fb29278f0c9a68940f70e958))

### Features

- **bench**: Replay stored delivery and capture its inputs on measured runs
  ([#561](https://github.com/liatrio-labs/claude-code-gauntlet/pull/561),
  [`14b4d33`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/14b4d33d1bc2e260fb29278f0c9a68940f70e958))

- **bench**: Trace disposition reasons and score body findings beside inline
  ([#561](https://github.com/liatrio-labs/claude-code-gauntlet/pull/561),
  [`14b4d33`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/14b4d33d1bc2e260fb29278f0c9a68940f70e958))

- **bench**: Trace disposition reasons and score body findings beside inline (#46)
  ([#561](https://github.com/liatrio-labs/claude-code-gauntlet/pull/561),
  [`14b4d33`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/14b4d33d1bc2e260fb29278f0c9a68940f70e958))

### Refactoring

- **bench**: Surface replay child errors and share the measured return budget fallback
  ([#561](https://github.com/liatrio-labs/claude-code-gauntlet/pull/561),
  [`14b4d33`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/14b4d33d1bc2e260fb29278f0c9a68940f70e958))


## v3.51.0 (2026-10-29)

### Features

- **bench**: Replay stored delivery and capture its inputs on measured runs
  ([#560](https://github.com/liatrio-labs/claude-code-gauntlet/pull/560),
  [`cedb75b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cedb75b67815030765ff2935878deca8f3a715ee))

- **bench**: Replay stored delivery and capture its inputs on measured runs (#46)
  ([#560](https://github.com/liatrio-labs/claude-code-gauntlet/pull/560),
  [`cedb75b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cedb75b67815030765ff2935878deca8f3a715ee))

### Refactoring

- **bench**: Surface replay child errors and share the measured return budget fallback
  ([#560](https://github.com/liatrio-labs/claude-code-gauntlet/pull/560),
  [`cedb75b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cedb75b67815030765ff2935878deca8f3a715ee))


## v3.50.2 (2026-10-28)

### Bug Fixes

- **bench**: Accept a run pair that starts together in the interleaving check
  ([#559](https://github.com/liatrio-labs/claude-code-gauntlet/pull/559),
  [`df3cc7d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/df3cc7d4c3d7d56f5c9f6f0d1678c99868f39cb6))

- **bench**: Accept a run pair that starts together in the interleaving check (#46)
  ([#559](https://github.com/liatrio-labs/claude-code-gauntlet/pull/559),
  [`df3cc7d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/df3cc7d4c3d7d56f5c9f6f0d1678c99868f39cb6))

### Refactoring

- **bench**: Name the pair and between-pair interleaving rules
  ([#559](https://github.com/liatrio-labs/claude-code-gauntlet/pull/559),
  [`df3cc7d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/df3cc7d4c3d7d56f5c9f6f0d1678c99868f39cb6))


## v3.50.1 (2026-10-28)

### Bug Fixes

- Place repeated anchors at the claimed line and accept 8-line quotes
  ([#556](https://github.com/liatrio-labs/claude-code-gauntlet/pull/556),
  [`8f234f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8f234f1f4260f2d8d7dc500e3870b16bec6fe0dc))

- Place repeated anchors at the claimed line and accept 8-line quotes (#46)
  ([#556](https://github.com/liatrio-labs/claude-code-gauntlet/pull/556),
  [`8f234f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8f234f1f4260f2d8d7dc500e3870b16bec6fe0dc))

### Testing

- Drop the anchor row the 8-line limit made vacuous
  ([#556](https://github.com/liatrio-labs/claude-code-gauntlet/pull/556),
  [`8f234f1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8f234f1f4260f2d8d7dc500e3870b16bec6fe0dc))


## v3.50.0 (2026-10-28)

### Bug Fixes

- Address gauntlet, Bugbot and code-quality review on location delivery
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))

- **location**: Treat a unique agent-written anchor as the finding's location
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))

### Chores

- **bench**: Drop the one-time location replay tool
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))

### Features

- Findings carry source anchors and resolve their own location (#46)
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))

- **bench**: Offline location replay over saved Verify inputs, and keep plausible claims in place
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))

- **context**: Number diff lines with their source lines and resolve anchors in code
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))

- **contract**: Declare the finding anchor and location status once in the registry
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))

- **contract**: Require the anchor in agent answers
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))

- **delivery**: Post, link and fence only locations the pipeline proved
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))

- **verify**: Place findings by their anchor before blame, membership and filtering
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))

### Testing

- **verify**: Write the diff fixture as bytes so its size matches on Windows
  ([#553](https://github.com/liatrio-labs/claude-code-gauntlet/pull/553),
  [`f703d93`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f703d935d9282db7b014247ee288f570cceba191))


## v3.49.3 (2026-10-28)

### Bug Fixes

- **bench**: Replay packet delivery under the packet's own plugin tree
  ([#555](https://github.com/liatrio-labs/claude-code-gauntlet/pull/555),
  [`1b44c47`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1b44c4717733b459935eb61e70146589a97e14bb))

- **bench**: Replay packet delivery under the packet's own plugin tree (#46)
  ([#555](https://github.com/liatrio-labs/claude-code-gauntlet/pull/555),
  [`1b44c47`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1b44c4717733b459935eb61e70146589a97e14bb))

- **bench**: Score-time delivery replay uses the run's own plugin tree
  ([#555](https://github.com/liatrio-labs/claude-code-gauntlet/pull/555),
  [`1b44c47`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1b44c4717733b459935eb61e70146589a97e14bb))

### Chores

- **deps**: Bump the actions group with 4 updates
  ([#552](https://github.com/liatrio-labs/claude-code-gauntlet/pull/552),
  [`8fdb81f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8fdb81ffeb007515b49c78c04a66a571b8c442c0))

### Refactoring

- **bench**: One treatment resolver and a single replay error vocabulary
  ([#555](https://github.com/liatrio-labs/claude-code-gauntlet/pull/555),
  [`1b44c47`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1b44c4717733b459935eb61e70146589a97e14bb))


## v3.49.2 (2026-10-27)

### Bug Fixes

- **bench**: Bind each wave's gate baseline at registration instead of one fixed release
  ([#554](https://github.com/liatrio-labs/claude-code-gauntlet/pull/554),
  [`350e9ac`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/350e9acec580cc8e233a39a24d31413ef1e64151))

### Chores

- **bench**: Drop the cloud-only host auth mode; ship runs on either auth
  ([#551](https://github.com/liatrio-labs/claude-code-gauntlet/pull/551),
  [`e6afe2e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e6afe2ef661881986d935d411affd060104731b4))

### Code Style

- **bench**: Ruff format simulation.py
  ([#551](https://github.com/liatrio-labs/claude-code-gauntlet/pull/551),
  [`e6afe2e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e6afe2ef661881986d935d411affd060104731b4))

### Refactoring

- **bench**: Simulation counts auth modes from the shared vocabulary
  ([#551](https://github.com/liatrio-labs/claude-code-gauntlet/pull/551),
  [`e6afe2e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e6afe2ef661881986d935d411affd060104731b4))


## v3.49.1 (2026-10-22)

### Bug Fixes

- **bench**: Host runs strip the cloud session's thinking budget instead of refusing it
  ([#548](https://github.com/liatrio-labs/claude-code-gauntlet/pull/548),
  [`ecb859d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ecb859dad50b270ba6d64f599fa59971739615f8))

- **bench**: Host runs strip the cloud session's thinking budget instead of refusing it (#46)
  ([#548](https://github.com/liatrio-labs/claude-code-gauntlet/pull/548),
  [`ecb859d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ecb859dad50b270ba6d64f599fa59971739615f8))

### Testing

- **bench**: The api-mode refusal case holds only the thinking budget
  ([#548](https://github.com/liatrio-labs/claude-code-gauntlet/pull/548),
  [`ecb859d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ecb859dad50b270ba6d64f599fa59971739615f8))


## v3.49.0 (2026-10-22)

### Bug Fixes

- **bench**: Host auth refuses an apiKeyHelper and strips Foundry; trim unused wire shapes and tests
  ([#547](https://github.com/liatrio-labs/claude-code-gauntlet/pull/547),
  [`dcc3cb6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/dcc3cb61e02a0b1c5817ce70341f7e512353d091))

### Features

- **bench**: Lane-blocked comparisons, a host auth mode for cloud sessions, and a window CLI
  ([#547](https://github.com/liatrio-labs/claude-code-gauntlet/pull/547),
  [`dcc3cb6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/dcc3cb61e02a0b1c5817ce70341f7e512353d091))

- **bench**: Lane-blocked comparisons, host auth for cloud sessions, window CLI (#46)
  ([#547](https://github.com/liatrio-labs/claude-code-gauntlet/pull/547),
  [`dcc3cb6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/dcc3cb61e02a0b1c5817ce70341f7e512353d091))

### Testing

- **bench**: The rescore and unbalanced-block cases name the refusal they prove
  ([#547](https://github.com/liatrio-labs/claude-code-gauntlet/pull/547),
  [`dcc3cb6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/dcc3cb61e02a0b1c5817ce70341f7e512353d091))


## v3.48.0 (2026-10-22)

### Bug Fixes

- **bench**: Early pass needs every harm check, ship keeps its non-mini test, precision skips
  excluded bugs ([#546](https://github.com/liatrio-labs/claude-code-gauntlet/pull/546),
  [`d96d824`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d96d824a62dcc1c0b9f450334f934137dfcc484c))

### Chores

- **skills**: Retire the build-review-md skill; the report tips toward REVIEW.md (#46 Wave 4)
  ([#545](https://github.com/liatrio-labs/claude-code-gauntlet/pull/545),
  [`1254267`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1254267ea627a3465bb7d9e4e843514ee3d7e0aa))

- **skills**: Retire the build-review-md skill; the report tips toward REVIEW.md instead
  ([#545](https://github.com/liatrio-labs/claude-code-gauntlet/pull/545),
  [`1254267`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1254267ea627a3465bb7d9e4e843514ee3d7e0aa))

### Documentation

- **skills**: Drop the preflight's pointer to the retired REVIEW.md notice
  ([#545](https://github.com/liatrio-labs/claude-code-gauntlet/pull/545),
  [`1254267`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1254267ea627a3465bb7d9e4e843514ee3d7e0aa))

- **skills**: REVIEW.md templates are starting points for writing one by hand
  ([#545](https://github.com/liatrio-labs/claude-code-gauntlet/pull/545),
  [`1254267`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1254267ea627a3465bb7d9e4e843514ee3d7e0aa))

### Features

- **bench**: Two-stage non-inferiority wave rule with harm checks, frozen with the contamination
  manifest ([#546](https://github.com/liatrio-labs/claude-code-gauntlet/pull/546),
  [`d96d824`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d96d824a62dcc1c0b9f450334f934137dfcc484c))

- **bench**: Two-stage non-inferiority wave rule with harm checks; freeze rule and contamination
  (#46) ([#546](https://github.com/liatrio-labs/claude-code-gauntlet/pull/546),
  [`d96d824`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d96d824a62dcc1c0b9f450334f934137dfcc484c))

### Testing

- **bench**: Consolidate the decision-rule proofs into transition data
  ([#546](https://github.com/liatrio-labs/claude-code-gauntlet/pull/546),
  [`d96d824`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d96d824a62dcc1c0b9f450334f934137dfcc484c))


## v3.47.1 (2026-10-21)

### Bug Fixes

- **skills**: Delivery guidance is read before every delivery, and every cross-reference names a
  real section ([#544](https://github.com/liatrio-labs/claude-code-gauntlet/pull/544),
  [`98ba611`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/98ba611205a8080295ea96d4e490c9066d7fdb6c))

- **skills**: Every run except headless chat delivery prints its completion summary
  ([#544](https://github.com/liatrio-labs/claude-code-gauntlet/pull/544),
  [`98ba611`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/98ba611205a8080295ea96d4e490c9066d7fdb6c))

- **skills**: Keep the measured code-gauntlet description until a rewrite passes the trigger evals
  ([#544](https://github.com/liatrio-labs/claude-code-gauntlet/pull/544),
  [`98ba611`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/98ba611205a8080295ea96d4e490c9066d7fdb6c))

- **skills**: Trigger evals grade activation mechanically, and the concise description stays
  ([#544](https://github.com/liatrio-labs/claude-code-gauntlet/pull/544),
  [`98ba611`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/98ba611205a8080295ea96d4e490c9066d7fdb6c))

### Documentation

- **skills**: Review fixes for pointers, the model-policy owner and history wording
  ([#544](https://github.com/liatrio-labs/claude-code-gauntlet/pull/544),
  [`98ba611`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/98ba611205a8080295ea96d4e490c9066d7fdb6c))

### Refactoring

- **skills**: Code-gauntlet skill as a router with phase references (#46 Wave 1)
  ([#544](https://github.com/liatrio-labs/claude-code-gauntlet/pull/544),
  [`98ba611`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/98ba611205a8080295ea96d4e490c9066d7fdb6c))

- **skills**: The code-gauntlet skill becomes a router, with phase detail read when its phase runs
  ([#544](https://github.com/liatrio-labs/claude-code-gauntlet/pull/544),
  [`98ba611`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/98ba611205a8080295ea96d4e490c9066d7fdb6c))


## v3.47.0 (2026-10-21)

### Bug Fixes

- **bench**: One-time evidence is written before it is spent, and windows plan their extension
  ([#543](https://github.com/liatrio-labs/claude-code-gauntlet/pull/543),
  [`465011c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/465011c16d8ba2c21600e2caf359d7f4a33638da))

### Features

- **bench**: Named populations, a counted look ledger, a groundedness audit, rule-driven comparison
  and simulation ([#543](https://github.com/liatrio-labs/claude-code-gauntlet/pull/543),
  [`465011c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/465011c16d8ba2c21600e2caf359d7f4a33638da))

- **bench**: Populations, look ledger, groundedness audit, rule-driven comparison and simulation
  (#46 stack 5/5) ([#543](https://github.com/liatrio-labs/claude-code-gauntlet/pull/543),
  [`465011c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/465011c16d8ba2c21600e2caf359d7f4a33638da))


## v3.46.0 (2026-10-21)

### Bug Fixes

- **bench**: The leak guard's identifier, holdout and policy rules each have a direct test
  ([#542](https://github.com/liatrio-labs/claude-code-gauntlet/pull/542),
  [`43da329`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/43da3293f4f1a36f74b07a6a4afe010f1edef824))

### Features

- **bench**: A leak guard over every agent-read surface, with an exact allowance list that must
  empty by Wave 2a ([#542](https://github.com/liatrio-labs/claude-code-gauntlet/pull/542),
  [`43da329`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/43da3293f4f1a36f74b07a6a4afe010f1edef824))

- **bench**: Leak guard over every agent-read surface with an exact allowance list (#46 stack 4/5)
  ([#542](https://github.com/liatrio-labs/claude-code-gauntlet/pull/542),
  [`43da329`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/43da3293f4f1a36f74b07a6a4afe010f1edef824))


## v3.45.0 (2026-10-21)

### Bug Fixes

- **bench**: Windowed runs pass their own drift check, and the model probe reads its argument
  ([#541](https://github.com/liatrio-labs/claude-code-gauntlet/pull/541),
  [`0f12d27`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0f12d275901b7dc088cd4fe469e5b77610277d3d))

### Features

- **bench**: Measurement windows, immutable attempts and trace collection (#46 stack 3/5)
  ([#541](https://github.com/liatrio-labs/claude-code-gauntlet/pull/541),
  [`0f12d27`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0f12d275901b7dc088cd4fe469e5b77610277d3d))

- **bench**: Measurement windows, immutable attempts and trace collection on the run path
  ([#541](https://github.com/liatrio-labs/claude-code-gauntlet/pull/541),
  [`0f12d27`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0f12d275901b7dc088cd4fe469e5b77610277d3d))


## v3.44.0 (2026-10-21)

### Bug Fixes

- **bench**: A run copied to another checkout keeps resolving its recorded payload
  ([#540](https://github.com/liatrio-labs/claude-code-gauntlet/pull/540),
  [`825af97`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/825af9786dfcc9735541add1ee01b5626362e3d3))

- **bench**: Review fixes for the scoring PR, and dead code removed to hold the coverage floor
  ([#540](https://github.com/liatrio-labs/claude-code-gauntlet/pull/540),
  [`825af97`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/825af9786dfcc9735541add1ee01b5626362e3d3))

### Features

- **bench**: One active golden epoch and immutable, cost-measured scoring (#46 stack 2/5)
  ([#540](https://github.com/liatrio-labs/claude-code-gauntlet/pull/540),
  [`825af97`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/825af9786dfcc9735541add1ee01b5626362e3d3))

- **bench**: One active golden epoch behind a value API, scored by the vendored upstream scorer
  ([#540](https://github.com/liatrio-labs/claude-code-gauntlet/pull/540),
  [`825af97`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/825af9786dfcc9735541add1ee01b5626362e3d3))


## v3.43.0 (2026-10-21)

### Bug Fixes

- **workflows**: Trace fields never reach checkpoints, cap_hit means the cap, and reason codes stay
  closed ([#539](https://github.com/liatrio-labs/claude-code-gauntlet/pull/539),
  [`d810a63`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d810a63735654d04a6217ce1b8b7190cc440e78f))

### Chores

- **bench**: Mint mini-20261020-030509-839b1886 as the baseline of record
  ([#536](https://github.com/liatrio-labs/claude-code-gauntlet/pull/536),
  [`94ea095`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/94ea095a89bfc2430814ff4e65db4ba790654fc7))

- **bench**: Mint the v3.42.49 paired mini as the baseline of record
  ([#536](https://github.com/liatrio-labs/claude-code-gauntlet/pull/536),
  [`94ea095`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/94ea095a89bfc2430814ff4e65db4ba790654fc7))

- **skills**: Drop a stray blank line
  ([#537](https://github.com/liatrio-labs/claude-code-gauntlet/pull/537),
  [`eb062a8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/eb062a84e935945a5f8de698c285fd802641b27c))

- **skills**: Fold the build lessons into existing next-issue sentences
  ([#537](https://github.com/liatrio-labs/claude-code-gauntlet/pull/537),
  [`eb062a8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/eb062a84e935945a5f8de698c285fd802641b27c))

- **skills**: Next-issue carries the build lessons from #46 Wave 0a
  ([#537](https://github.com/liatrio-labs/claude-code-gauntlet/pull/537),
  [`eb062a8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/eb062a84e935945a5f8de698c285fd802641b27c))

- **skills**: Next-issue settles rulings before the spec and checks them on real data
  ([#537](https://github.com/liatrio-labs/claude-code-gauntlet/pull/537),
  [`eb062a8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/eb062a84e935945a5f8de698c285fd802641b27c))

### Documentation

- **bench**: State the paired-mini leg cost from the ledger
  ([#536](https://github.com/liatrio-labs/claude-code-gauntlet/pull/536),
  [`94ea095`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/94ea095a89bfc2430814ff4e65db4ba790654fc7))

### Features

- **workflows**: An opt-in measurement trace that leaves every review unchanged
  ([#539](https://github.com/liatrio-labs/claude-code-gauntlet/pull/539),
  [`d810a63`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d810a63735654d04a6217ce1b8b7190cc440e78f))

- **workflows**: Opt-in measurement trace that leaves every review unchanged (#46 stack 1/5)
  ([#539](https://github.com/liatrio-labs/claude-code-gauntlet/pull/539),
  [`d810a63`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d810a63735654d04a6217ce1b8b7190cc440e78f))


## v3.42.49 (2026-10-20)

### Bug Fixes

- Bind the verify diff source into the whole-attempt context proof
  ([#535](https://github.com/liatrio-labs/claude-code-gauntlet/pull/535),
  [`da5f8b2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/da5f8b21a3f88be3d011fc0d53081b1b467fa39c))

- Trust verify decisions per finding so one mistyped record no longer degrades its slice
  ([#535](https://github.com/liatrio-labs/claude-code-gauntlet/pull/535),
  [`da5f8b2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/da5f8b21a3f88be3d011fc0d53081b1b467fa39c))

### Chores

- **bench**: Carry a live GitHub token to children, retry pre-workflow stops, match artifact shas
  exactly ([#534](https://github.com/liatrio-labs/claude-code-gauntlet/pull/534),
  [`8c6cc05`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c6cc05a2a0c6f48bf0976c491077577a8d20a9a))

- **bench**: Live GitHub token for children, retryable pre-workflow stops, exact artifact shas
  ([#534](https://github.com/liatrio-labs/claude-code-gauntlet/pull/534),
  [`8c6cc05`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c6cc05a2a0c6f48bf0976c491077577a8d20a9a))

### Documentation

- Describe per-finding verify trust in the dispatch and receipt references
  ([#535](https://github.com/liatrio-labs/claude-code-gauntlet/pull/535),
  [`da5f8b2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/da5f8b21a3f88be3d011fc0d53081b1b467fa39c))

### Refactoring

- **bench**: Flatten the session transcript reader
  ([#534](https://github.com/liatrio-labs/claude-code-gauntlet/pull/534),
  [`8c6cc05`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c6cc05a2a0c6f48bf0976c491077577a8d20a9a))

### Testing

- **bench**: Prove the GITHUB_TOKEN preflight, scope the auth note, drop a dead fake branch
  ([#534](https://github.com/liatrio-labs/claude-code-gauntlet/pull/534),
  [`8c6cc05`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c6cc05a2a0c6f48bf0976c491077577a8d20a9a))


## v3.42.48 (2026-10-20)

### Bug Fixes

- Send verify slices as decision inputs the executor cannot reorder
  ([#531](https://github.com/liatrio-labs/claude-code-gauntlet/pull/531),
  [`b5f74e6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b5f74e64f90a63935261effd2e5145e0ec3a5182))

- The verify slice carries only decision inputs, so an executor copy cannot reorder an unordered
  list ([#531](https://github.com/liatrio-labs/claude-code-gauntlet/pull/531),
  [`b5f74e6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b5f74e64f90a63935261effd2e5145e0ec3a5182))


## v3.42.47 (2026-10-19)

### Bug Fixes

- Audit removed tests against surviving coverage
  ([#530](https://github.com/liatrio-labs/claude-code-gauntlet/pull/530),
  [`0c92c70`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c92c70a7ae074bcfcc6ad99f1f69cbc91fe8be7))


## v3.42.46 (2026-10-19)

### Bug Fixes

- Prove resumed checkpoints against a producer checksum
  ([#528](https://github.com/liatrio-labs/claude-code-gauntlet/pull/528),
  [`f442235`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f442235a284dc51fdc6cd6f8b1bb6091e00414a6))


## v3.42.45 (2026-10-19)

### Bug Fixes

- Rewrite repository-root host paths in delivered review text
  ([#527](https://github.com/liatrio-labs/claude-code-gauntlet/pull/527),
  [`712446f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/712446fd98692bbd2d98c0911d0aeab6fe3e435c))


## v3.42.44 (2026-10-19)

### Bug Fixes

- Check the delivered report for host paths in the live job
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))

- Drop the unread host_platform identity and pin the allowlist pair
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))

- Emit the retry task path in wire form and run Bash tests from files
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))

- Live job checks host-path disclosure, Windows-safe diff fixture
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))

- Pin forge status, branch and local diffs, and branch composites
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))

- Pin the changed-files producer for branch and local reviews
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))

- Run on Windows with one forward-slash drive path form
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))

- Test a distinct repo root and tidy the git file listing
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))

- Windows CI shell, case-insensitive drive paths, derived platform
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))

### Chores

- **deps**: Bump the actions group with 3 updates
  ([#524](https://github.com/liatrio-labs/claude-code-gauntlet/pull/524),
  [`f7f7597`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f7f7597a8f9fbfef3ed657720b8361126289a4d4))

### Documentation

- Claim native Windows support after a passing live run
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))

### Refactoring

- Move the verify command comment to the function it describes
  ([#523](https://github.com/liatrio-labs/claude-code-gauntlet/pull/523),
  [`4b0d34f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4b0d34f9fa1481bc6902e33f46b9cbd035907872))


## v3.42.43 (2026-10-17)

### Bug Fixes

- Align the validator agent with one entry per finding
  ([#522](https://github.com/liatrio-labs/claude-code-gauntlet/pull/522),
  [`fab1f02`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fab1f02e0f913d447dde1a5d6b8c07011d7a6ee8))

- Hold back findings that skipped validation or verification
  ([#522](https://github.com/liatrio-labs/claude-code-gauntlet/pull/522),
  [`fab1f02`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fab1f02e0f913d447dde1a5d6b8c07011d7a6ee8))

### Refactoring

- Name the G3 held-back read and match gap separators
  ([#522](https://github.com/liatrio-labs/claude-code-gauntlet/pull/522),
  [`fab1f02`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fab1f02e0f913d447dde1a5d6b8c07011d7a6ee8))

### Testing

- Pin the undecodable checkpoint path in G3
  ([#522](https://github.com/liatrio-labs/claude-code-gauntlet/pull/522),
  [`fab1f02`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fab1f02e0f913d447dde1a5d6b8c07011d7a6ee8))


## v3.42.42 (2026-10-17)

### Bug Fixes

- Bound checksum fallback reads and prove the list formula
  ([#521](https://github.com/liatrio-labs/claude-code-gauntlet/pull/521),
  [`e84b997`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e84b9978d9d70809bd9a59074075ef7643026d28))

- Prove stamped REVIEW.md text against the collected file
  ([#521](https://github.com/liatrio-labs/claude-code-gauntlet/pull/521),
  [`e84b997`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e84b9978d9d70809bd9a59074075ef7643026d28))

- Trim review text in linear time
  ([#521](https://github.com/liatrio-labs/claude-code-gauntlet/pull/521),
  [`e84b997`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e84b9978d9d70809bd9a59074075ef7643026d28))

### Refactoring

- Drop the dead file-cap arm from the checksum fallback
  ([#521](https://github.com/liatrio-labs/claude-code-gauntlet/pull/521),
  [`e84b997`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e84b9978d9d70809bd9a59074075ef7643026d28))

### Testing

- Give subprocess timing rows room for coverage tracing
  ([#521](https://github.com/liatrio-labs/claude-code-gauntlet/pull/521),
  [`e84b997`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e84b9978d9d70809bd9a59074075ef7643026d28))


## v3.42.41 (2026-10-17)

### Bug Fixes

- Count only space and tab as blank and ignore leading field blanks
  ([#520](https://github.com/liatrio-labs/claude-code-gauntlet/pull/520),
  [`265c972`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/265c97259c6ec3c4dabde31d60382136c508034d))

- Gate outbound escape relaxation on a structural rule
  ([#520](https://github.com/liatrio-labs/claude-code-gauntlet/pull/520),
  [`265c972`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/265c97259c6ec3c4dabde31d60382136c508034d))

- Mask imports and relax outbound escapes by CommonMark block structure
  ([#520](https://github.com/liatrio-labs/claude-code-gauntlet/pull/520),
  [`265c972`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/265c97259c6ec3c4dabde31d60382136c508034d))

- Relax outbound escapes only where both field-start readings agree
  ([#520](https://github.com/liatrio-labs/claude-code-gauntlet/pull/520),
  [`265c972`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/265c97259c6ec3c4dabde31d60382136c508034d))

### Refactoring

- Hold HTML-block rules and fence runs in frozen records
  ([#520](https://github.com/liatrio-labs/claude-code-gauntlet/pull/520),
  [`265c972`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/265c97259c6ec3c4dabde31d60382136c508034d))

### Testing

- Pin trusted-fence code lines as verbatim under the inert gate
  ([#520](https://github.com/liatrio-labs/claude-code-gauntlet/pull/520),
  [`265c972`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/265c97259c6ec3c4dabde31d60382136c508034d))


## v3.42.40 (2026-10-17)

### Bug Fixes

- Honour the user's model alias mapping on first-party sessions
  ([#519](https://github.com/liatrio-labs/claude-code-gauntlet/pull/519),
  [`8944a92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8944a92bddf901fbc98b20e7be3461bfce896452))

### Testing

- Cut new mapping tests to the rows a kill matrix needs
  ([#519](https://github.com/liatrio-labs/claude-code-gauntlet/pull/519),
  [`8944a92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8944a92bddf901fbc98b20e7be3461bfce896452))

- Iterate a copy of the environment and drop an unencodable args row
  ([#519](https://github.com/liatrio-labs/claude-code-gauntlet/pull/519),
  [`8944a92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8944a92bddf901fbc98b20e7be3461bfce896452))

- Restore the CLI proof that capture reads the process environment
  ([#519](https://github.com/liatrio-labs/claude-code-gauntlet/pull/519),
  [`8944a92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8944a92bddf901fbc98b20e7be3461bfce896452))


## v3.42.39 (2026-10-17)

### Bug Fixes

- Document web_origin and trim redundant host test rows
  ([#518](https://github.com/liatrio-labs/claude-code-gauntlet/pull/518),
  [`71eb480`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/71eb48036a0ee28031b1d85343f1c4cd386b82d2))

- Pass the PR's GitHub host on every gh call
  ([#518](https://github.com/liatrio-labs/claude-code-gauntlet/pull/518),
  [`71eb480`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/71eb48036a0ee28031b1d85343f1c4cd386b82d2))

### Refactoring

- Resolve --pr-url in one helper and name the gh --repo value
  ([#518](https://github.com/liatrio-labs/claude-code-gauntlet/pull/518),
  [`71eb480`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/71eb48036a0ee28031b1d85343f1c4cd386b82d2))


## v3.42.38 (2026-10-16)

### Bug Fixes

- Decide PR/MR eligibility in a script and list changed files through one source
  ([#517](https://github.com/liatrio-labs/claude-code-gauntlet/pull/517),
  [`4429d57`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4429d576d18951d80c78cb0bf3dea7a700559e56))

- Decide PR/MR eligibility in a script instead of skill prose
  ([#517](https://github.com/liatrio-labs/claude-code-gauntlet/pull/517),
  [`4429d57`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4429d576d18951d80c78cb0bf3dea7a700559e56))

- Harden PR file listing and trim eligibility tests
  ([#517](https://github.com/liatrio-labs/claude-code-gauntlet/pull/517),
  [`4429d57`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4429d576d18951d80c78cb0bf3dea7a700559e56))

- Split listing records on newline only and print the GitLab file list
  ([#517](https://github.com/liatrio-labs/claude-code-gauntlet/pull/517),
  [`4429d57`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4429d576d18951d80c78cb0bf3dea7a700559e56))

### Refactoring

- Select the forge adapter through make_forge in fetch_pr_view
  ([#517](https://github.com/liatrio-labs/claude-code-gauntlet/pull/517),
  [`4429d57`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4429d576d18951d80c78cb0bf3dea7a700559e56))

### Testing

- Drop the in-suite mutant test; the kill matrix runs out of tree
  ([#517](https://github.com/liatrio-labs/claude-code-gauntlet/pull/517),
  [`4429d57`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4429d576d18951d80c78cb0bf3dea7a700559e56))


## v3.42.37 (2026-10-16)

### Bug Fixes

- Allow the Windows path separator in the shell-safety check
  ([#515](https://github.com/liatrio-labs/claude-code-gauntlet/pull/515),
  [`f346077`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f346077f70c7864e23ea6790fe63a1e659c0945f))

- Keep skill paths and JSON out of shell re-parsing
  ([#515](https://github.com/liatrio-labs/claude-code-gauntlet/pull/515),
  [`f346077`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f346077f70c7864e23ea6790fe63a1e659c0945f))

- Refuse a shell-active repository path in ensure_output_dir
  ([#515](https://github.com/liatrio-labs/claude-code-gauntlet/pull/515),
  [`f346077`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f346077f70c7864e23ea6790fe63a1e659c0945f))


## v3.42.36 (2026-10-16)

### Bug Fixes

- Break issue, merge request, label and milestone references in posted prose
  ([#514](https://github.com/liatrio-labs/claude-code-gauntlet/pull/514),
  [`1f02fec`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1f02fec5aac1616738a8f47476bac030214730cc))

- Posted prose no longer creates issue, merge request, label, milestone, epic or wiki references on
  GitHub or GitLab; reference-shaped issue and merge request URLs become inline code
  ([#514](https://github.com/liatrio-labs/claude-code-gauntlet/pull/514),
  [`1f02fec`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1f02fec5aac1616738a8f47476bac030214730cc))


## v3.42.35 (2026-10-16)

### Bug Fixes

- Read review markers only from the poster's own trailing footer
  ([#513](https://github.com/liatrio-labs/claude-code-gauntlet/pull/513),
  [`f46cdde`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f46cdde92278193bffc568416faa6b1a03ac42bf))

- Read the trailing summary marker in linear time
  ([#513](https://github.com/liatrio-labs/claude-code-gauntlet/pull/513),
  [`f46cdde`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f46cdde92278193bffc568416faa6b1a03ac42bf))

### Code Style

- Format the posting fixture author lines
  ([#513](https://github.com/liatrio-labs/claude-code-gauntlet/pull/513),
  [`f46cdde`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f46cdde92278193bffc568416faa6b1a03ac42bf))

### Documentation

- Point headless mode at the prior-review trust rules
  ([#513](https://github.com/liatrio-labs/claude-code-gauntlet/pull/513),
  [`f46cdde`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f46cdde92278193bffc568416faa6b1a03ac42bf))

### Testing

- Make two split expected strings explicit
  ([#513](https://github.com/liatrio-labs/claude-code-gauntlet/pull/513),
  [`f46cdde`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f46cdde92278193bffc568416faa6b1a03ac42bf))


## v3.42.34 (2026-10-15)

### Bug Fixes

- Neutralize every block tag inside wrapped reviewed text, not only the block's own closer
  ([#512](https://github.com/liatrio-labs/claude-code-gauntlet/pull/512),
  [`242ecfc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/242ecfced40c6a740de7e3e36fd4c76fcc3ac710))


## v3.42.33 (2026-10-15)

### Bug Fixes

- Close untrusted and rules blocks with a per-block id the reviewed text cannot predict
  ([#510](https://github.com/liatrio-labs/claude-code-gauntlet/pull/510),
  [`fe63771`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fe63771cb85c904c3cee7a05ba8b56bfa314a2fd))


## v3.42.32 (2026-10-15)

### Bug Fixes

- Keep branch names out of shell text in branch-comparison reviews
  ([#508](https://github.com/liatrio-labs/claude-code-gauntlet/pull/508),
  [`fe5edeb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fe5edeb757ccdef3b48519a74c020d21fcb6b6b8))


## v3.42.31 (2026-10-15)

### Bug Fixes

- Neutralize a block's own closing tag inside the reviewed text it wraps
  ([#506](https://github.com/liatrio-labs/claude-code-gauntlet/pull/506),
  [`9d35111`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9d351110c1b82d957ae19e86ceeb984329f7a383))


## v3.42.30 (2026-10-15)

### Bug Fixes

- Keep PR titles and changed-file paths out of model-typed shell text
  ([#505](https://github.com/liatrio-labs/claude-code-gauntlet/pull/505),
  [`4f19fa8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4f19fa8358f77997122537f120f3de6e735ca0fe))

### Chores

- **deps**: Bump the actions group with 5 updates
  ([#491](https://github.com/liatrio-labs/claude-code-gauntlet/pull/491),
  [`26a5436`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/26a543609948d2020c83b79f6b085e7e9fcf49cf))

### Refactoring

- Address gauntlet findings on slice 21
  ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Cut the delivery, outbound text and gate tests to the sizing bar
  ([#501](https://github.com/liatrio-labs/claude-code-gauntlet/pull/501),
  [`4d3a760`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4d3a7608ab838f1032c06ee4fa02b32a9df14951))

- Cut the forge, marker, prior-review, CLI-support and dev-tooling tests to the sizing bar
  ([#503](https://github.com/liatrio-labs/claude-code-gauntlet/pull/503),
  [`094e835`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/094e835925ec777639b479bb6373fc6a053d199e))

- Cut the generator, config, project-rule and FIX task tests to the sizing bar
  ([#500](https://github.com/liatrio-labs/claude-code-gauntlet/pull/500),
  [`9c5cc8f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c5cc8f0ba6121a8aff12f1c8957056a4a549956))

- Cut the persistence, checkpoint, verify, args, report and build tests to the sizing bar
  ([#504](https://github.com/liatrio-labs/claude-code-gauntlet/pull/504),
  [`82c301e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/82c301e6e3c80cf9f2960efd051a5df27ab3afcc))

- Cut the verify, diff, artifact and Phase 2 helper tests to the sizing bar
  ([#502](https://github.com/liatrio-labs/claude-code-gauntlet/pull/502),
  [`af136be`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/af136be4888a9897435ce82bd4038a186fca6c71))

- Remove Command.legacy and the migration lists, convert the last unittest suites, enforce the
  design everywhere ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Slice 21 review fixes ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Slice 21 stage A1 ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Slice 21 stage A2 ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Slice 21 stage A3 ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Slice 21 stage A4 ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Slice 21 stage A5 ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Slice 21 stage B1 ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Slice 21 stage B2 ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Slice 21 stage C1 ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

- Slice 21 stage C2 ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))

### Testing

- Consolidate the repository guard tests, split the render-probe recorder, add an opt-in GitHub
  render canary ([#493](https://github.com/liatrio-labs/claude-code-gauntlet/pull/493),
  [`4933da0`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4933da025593f50eb60fc8ab5d9412596d465e26))

- Use the imported types directly in casts
  ([#494](https://github.com/liatrio-labs/claude-code-gauntlet/pull/494),
  [`3a569db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a569db2c78f6278d44255296a073470291a6da1))


## v3.42.29 (2026-10-13)

### Bug Fixes

- Report lines outside the Summary pass the outbound line contract
  ([#492](https://github.com/liatrio-labs/claude-code-gauntlet/pull/492),
  [`205de2e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/205de2e87fa5df9d5368370a372bb586cebb55eb))

### Refactoring

- Finish splitting stages.js; merge takes structured findings
  ([#490](https://github.com/liatrio-labs/claude-code-gauntlet/pull/490),
  [`2bd4047`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2bd404761c7f69fe5fd9cb48a1ed7ae7eff463ab))

- One generated-target engine, generators and the style hook as Commands
  ([#486](https://github.com/liatrio-labs/claude-code-gauntlet/pull/486),
  [`b00dbac`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b00dbacd019a8970a014f419303771bc48a47f48))

- Split the workflow args, filter and report modules; report lines take the outbound contract
  ([#492](https://github.com/liatrio-labs/claude-code-gauntlet/pull/492),
  [`205de2e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/205de2e87fa5df9d5368370a372bb586cebb55eb))

- Verify wire and verify stage out of stages.js
  ([#487](https://github.com/liatrio-labs/claude-code-gauntlet/pull/487),
  [`4759cc2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4759cc20821529711ed12bbb673405d64d3bf377))


## v3.42.28 (2026-10-09)

### Bug Fixes

- A project import skipped as a review-rules source reports that target's unfollowed files as a gap
  ([#485](https://github.com/liatrio-labs/claude-code-gauntlet/pull/485),
  [`0a20a35`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0a20a35777fe1855f2df6bd439a897a7198538ca))

### Refactoring

- Config, output dir, project rules and fix tasks as Commands, unfollowed review imports as a gap
  ([#485](https://github.com/liatrio-labs/claude-code-gauntlet/pull/485),
  [`0a20a35`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0a20a35777fe1855f2df6bd439a897a7198538ca))


## v3.42.27 (2026-10-09)

### Bug Fixes

- Assemble_artifacts confines its derived post-review and checkpoint writes to the plan file's
  directory ([#484](https://github.com/liatrio-labs/claude-code-gauntlet/pull/484),
  [`1323a51`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1323a51849b783f276c1b59d1cd72f5b614bf9b3))

### Refactoring

- Task output in gauntlet.tasks, injectable task roots, await, materialize and assemble as Commands
  ([#484](https://github.com/liatrio-labs/claude-code-gauntlet/pull/484),
  [`1323a51`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1323a51849b783f276c1b59d1cd72f5b614bf9b3))


## v3.42.26 (2026-10-08)

### Bug Fixes

- Terminate git arguments in verify so a base branch or symbol cannot be read as an option
  ([#483](https://github.com/liatrio-labs/claude-code-gauntlet/pull/483),
  [`a225822`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a22582204fe9a2e15407846deca2e59799cbfb7a))

### Refactoring

- Verify split into wire and decide, per-run VerifyContext, verify_findings as a Command
  ([#483](https://github.com/liatrio-labs/claude-code-gauntlet/pull/483),
  [`a225822`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a22582204fe9a2e15407846deca2e59799cbfb7a))


## v3.42.25 (2026-10-08)

### Bug Fixes

- Refuse malformed post_review input before anything is posted
  ([#482](https://github.com/liatrio-labs/claude-code-gauntlet/pull/482),
  [`afcc439`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/afcc439f89b14f71661aa066ee88c686e46bd606))

### Refactoring

- Posting state in a DeliverySession, one delivery plan for both forges, post_review as a Command
  ([#481](https://github.com/liatrio-labs/claude-code-gauntlet/pull/481),
  [`e4b0392`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e4b039296c78134fced2816096dc9cbdba3b90c0))

- Pure suggested-fix gate, one compose module, report_patches as a Command
  ([#479](https://github.com/liatrio-labs/claude-code-gauntlet/pull/479),
  [`9a38ad1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a38ad19fc82a1920bc7868be5573bfc8ecd426e))


## v3.42.24 (2026-10-07)

### Bug Fixes

- Keep finding text visible after a footnote opener closed on a later line
  ([#478](https://github.com/liatrio-labs/claude-code-gauntlet/pull/478),
  [`b5eddbe`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b5eddbe287a3b4b930dccc8bbcb800a0a8784185))

### Chores

- Slim agent instructions to AGENTS.md only
  ([#477](https://github.com/liatrio-labs/claude-code-gauntlet/pull/477),
  [`0c6a8b0`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6a8b0dae03d714bc86848058aa9327ad716983))


## v3.42.23 (2026-10-06)

### Bug Fixes

- Neutralize prose fence info strings, contain GitLab's second parse and make outbound preparation
  linear ([#476](https://github.com/liatrio-labs/claude-code-gauntlet/pull/476),
  [`5da8b53`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5da8b536f1e327579196a4c789e8ce695355277e))


## v3.42.22 (2026-10-06)

### Bug Fixes

- Neutralize images, wikilinks and reference definitions in posted prose; give outbound text and the
  fold their own modules ([#473](https://github.com/liatrio-labs/claude-code-gauntlet/pull/473),
  [`687c3d9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/687c3d9578ef1f30730ba35dcb57a497d369b7e0))

### Continuous Integration

- Replace the unstartable marketplace publish with a bump script and a weekly reminder
  ([#469](https://github.com/liatrio-labs/claude-code-gauntlet/pull/469),
  [`d162c52`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d162c52e2775ba282a40fe952d20dac1d8077c2a))


## v3.42.21 (2026-10-05)

### Bug Fixes

- Keep the agents rule note within the instruction byte budget
  ([#467](https://github.com/liatrio-labs/claude-code-gauntlet/pull/467),
  [`c62f29f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c62f29f4e9b40ea545d53d60df29a8985012de91))

- Stop the agents folder's rule files registering as subagents
  ([#467](https://github.com/liatrio-labs/claude-code-gauntlet/pull/467),
  [`c62f29f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c62f29f4e9b40ea545d53d60df29a8985012de91))

### Chores

- Clear the marketplace scanner's false positives and guard against new ones
  ([#464](https://github.com/liatrio-labs/claude-code-gauntlet/pull/464),
  [`0af2228`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0af22289a5ab1acb4879eff8af565237d6a1bb6e))

- Reshape literals a marketplace scanner reads as secrets and eval
  ([#464](https://github.com/liatrio-labs/claude-code-gauntlet/pull/464),
  [`0af2228`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0af22289a5ab1acb4879eff8af565237d6a1bb6e))

- Triage out-of-scope findings in /next-issue instead of filing each one
  ([#461](https://github.com/liatrio-labs/claude-code-gauntlet/pull/461),
  [`dcd856d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/dcd856d0b9565dea7c6bb0b4fe53afcc9148b74e))

### Continuous Integration

- Run the plugin catalog's scanner on pull requests and main
  ([#466](https://github.com/liatrio-labs/claude-code-gauntlet/pull/466),
  [`ba43d4c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ba43d4c4d265b521b97f7ccdab36d38cc527f54b))

- State what the scanner pin guarantees and scope the remedy
  ([#466](https://github.com/liatrio-labs/claude-code-gauntlet/pull/466),
  [`ba43d4c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ba43d4c4d265b521b97f7ccdab36d38cc527f54b))

### Documentation

- Add the pipeline overview to the README and a how-it-works page
  ([#463](https://github.com/liatrio-labs/claude-code-gauntlet/pull/463),
  [`4fd6e16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4fd6e164e746d8a046d2dd57e98dec41b21604ba))

- Align the plugin manifests and policy docs with the README
  ([#463](https://github.com/liatrio-labs/claude-code-gauntlet/pull/463),
  [`4fd6e16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4fd6e164e746d8a046d2dd57e98dec41b21604ba))

- Correct ten labels in the detailed pipeline diagram
  ([#463](https://github.com/liatrio-labs/claude-code-gauntlet/pull/463),
  [`4fd6e16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4fd6e164e746d8a046d2dd57e98dec41b21604ba))

- Rewrite the README for first-time visitors
  ([#463](https://github.com/liatrio-labs/claude-code-gauntlet/pull/463),
  [`4fd6e16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4fd6e164e746d8a046d2dd57e98dec41b21604ba))

- Say up to seven agents in the README opening
  ([#463](https://github.com/liatrio-labs/claude-code-gauntlet/pull/463),
  [`4fd6e16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4fd6e164e746d8a046d2dd57e98dec41b21604ba))

- Scope three README statements to what the code does
  ([#463](https://github.com/liatrio-labs/claude-code-gauntlet/pull/463),
  [`4fd6e16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4fd6e164e746d8a046d2dd57e98dec41b21604ba))

### Refactoring

- Give the bench scripts path insert one home (#454, #456)
  ([#457](https://github.com/liatrio-labs/claude-code-gauntlet/pull/457),
  [`e4bdea8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e4bdea8d3a37dbf991ca935732359d40674b235f))

- Scan Markdown fences with one state machine (#413, #359)
  ([#459](https://github.com/liatrio-labs/claude-code-gauntlet/pull/459),
  [`d467e00`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d467e004f6f13f3c1ed07e148399b605a09f9dc7))

- Tighten the markdown module after review round 1
  ([#459](https://github.com/liatrio-labs/claude-code-gauntlet/pull/459),
  [`d467e00`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d467e004f6f13f3c1ed07e148399b605a09f9dc7))

### Testing

- Compact the collector probe table and restore the render why
  ([#459](https://github.com/liatrio-labs/claude-code-gauntlet/pull/459),
  [`d467e00`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d467e004f6f13f3c1ed07e148399b605a09f9dc7))

- Cover each branch of the scanner guard with a sanity row
  ([#464](https://github.com/liatrio-labs/claude-code-gauntlet/pull/464),
  [`0af2228`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0af22289a5ab1acb4879eff8af565237d6a1bb6e))

- Guard tracked files against the marketplace scanner's secret and eval rules
  ([#464](https://github.com/liatrio-labs/claude-code-gauntlet/pull/464),
  [`0af2228`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0af22289a5ab1acb4879eff8af565237d6a1bb6e))

- Keep the issue number out of the xfail reason
  ([#459](https://github.com/liatrio-labs/claude-code-gauntlet/pull/459),
  [`d467e00`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d467e004f6f13f3c1ed07e148399b605a09f9dc7))

- List every file in agents/ except the rule files
  ([#467](https://github.com/liatrio-labs/claude-code-gauntlet/pull/467),
  [`c62f29f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c62f29f4e9b40ea545d53d60df29a8985012de91))

- Never exempt an AWS secret assignment in the scanner guard
  ([#464](https://github.com/liatrio-labs/claude-code-gauntlet/pull/464),
  [`0af2228`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0af22289a5ab1acb4879eff8af565237d6a1bb6e))

- Require a synthetic payload for the guard's provider exemption
  ([#464](https://github.com/liatrio-labs/claude-code-gauntlet/pull/464),
  [`0af2228`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0af22289a5ab1acb4879eff8af565237d6a1bb6e))


## v3.42.20 (2026-10-02)

### Bug Fixes

- Address round 1 review of the bench hunk slicer
  ([#455](https://github.com/liatrio-labs/claude-code-gauntlet/pull/455),
  [`73f1f6c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/73f1f6cc2f825298065bff6336e70de9a8cc7899))

- Address round 2 review and gauntlet findings on the bench hunk slicer
  ([#455](https://github.com/liatrio-labs/claude-code-gauntlet/pull/455),
  [`73f1f6c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/73f1f6cc2f825298065bff6336e70de9a8cc7899))

### Refactoring

- Add typed diff events, DiffFacts and named path policies
  ([#452](https://github.com/liatrio-labs/claude-code-gauntlet/pull/452),
  [`3494e64`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3494e64530baa80c0caba68684565047fb0a7de0))

- Address gauntlet findings on the diff-facts slice
  ([#452](https://github.com/liatrio-labs/claude-code-gauntlet/pull/452),
  [`3494e64`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3494e64530baa80c0caba68684565047fb0a7de0))

- Build the bench hunk slicer on the gauntlet diff walker
  ([#455](https://github.com/liatrio-labs/claude-code-gauntlet/pull/455),
  [`73f1f6c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/73f1f6cc2f825298065bff6336e70de9a8cc7899))

- Build the bench hunk slicer on the gauntlet diff walker (#453)
  ([#455](https://github.com/liatrio-labs/claude-code-gauntlet/pull/455),
  [`73f1f6c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/73f1f6cc2f825298065bff6336e70de9a8cc7899))

- Move posting, the fix gate and the patch report onto DiffFacts
  ([#452](https://github.com/liatrio-labs/claude-code-gauntlet/pull/452),
  [`3494e64`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3494e64530baa80c0caba68684565047fb0a7de0))

- Move verify and numstat onto gauntlet.diff and consolidate the diff tests
  ([#452](https://github.com/liatrio-labs/claude-code-gauntlet/pull/452),
  [`3494e64`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3494e64530baa80c0caba68684565047fb0a7de0))

- Parse unified diffs once into typed diff facts (#412)
  ([#452](https://github.com/liatrio-labs/claude-code-gauntlet/pull/452),
  [`3494e64`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3494e64530baa80c0caba68684565047fb0a7de0))

- Restore diff rationale comments and pin inherited gaps
  ([#452](https://github.com/liatrio-labs/claude-code-gauntlet/pull/452),
  [`3494e64`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3494e64530baa80c0caba68684565047fb0a7de0))


## v3.42.19 (2026-10-02)

### Bug Fixes

- Derive the detector slug from the whole-remote grammar
  ([#451](https://github.com/liatrio-labs/claude-code-gauntlet/pull/451),
  [`594efcf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/594efcf06f8fc594928e1157f825af201cd35d65))

- Derive the detector slug from the whole-remote grammar (#450)
  ([#451](https://github.com/liatrio-labs/claude-code-gauntlet/pull/451),
  [`594efcf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/594efcf06f8fc594928e1157f825af201cd35d65))

### Testing

- Pin the path guards and the rejected-host slug; drop the private-regex patch
  ([#451](https://github.com/liatrio-labs/claude-code-gauntlet/pull/451),
  [`594efcf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/594efcf06f8fc594928e1157f825af201cd35d65))


## v3.42.18 (2026-10-02)

### Bug Fixes

- Match forge hosts exactly and put GitHub and GitLab access behind one Forge interface (#411, #431)
  ([#449](https://github.com/liatrio-labs/claude-code-gauntlet/pull/449),
  [`d84bf59`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d84bf59c9084dbdae6b231441e0accbfa6103608))


## v3.42.17 (2026-10-01)

### Bug Fixes

- Derived home wins, one sticky matcher per spelling, scheme-token boundary for file:
  ([#448](https://github.com/liatrio-labs/claude-code-gauntlet/pull/448),
  [`9c38e92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c38e92eb9cb3030f4a604109d2d5d78decd421e))

- Keep the host-path scan linear on slash runs and pin the option-flag rules
  ([#448](https://github.com/liatrio-labs/claude-code-gauntlet/pull/448),
  [`9c38e92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c38e92eb9cb3030f4a604109d2d5d78decd421e))

- Widen host-path-text detection to home, case and percent-encoded spellings
  ([#448](https://github.com/liatrio-labs/claude-code-gauntlet/pull/448),
  [`9c38e92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c38e92eb9cb3030f4a604109d2d5d78decd421e))

- Widen host-path-text detection to home, case and percent-encoded spellings (#446)
  ([#448](https://github.com/liatrio-labs/claude-code-gauntlet/pull/448),
  [`9c38e92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c38e92eb9cb3030f4a604109d2d5d78decd421e))

### Documentation

- Describe the wider host-path-text trigger
  ([#448](https://github.com/liatrio-labs/claude-code-gauntlet/pull/448),
  [`9c38e92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c38e92eb9cb3030f4a604109d2d5d78decd421e))


## v3.42.16 (2026-10-01)

### Bug Fixes

- Disclose host paths in finding free text with a gap
  ([#447](https://github.com/liatrio-labs/claude-code-gauntlet/pull/447),
  [`f2c0093`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f2c0093c2d25c5e250d2ca5f4dc2afece5d53474))

- Disclose host paths in finding free text with a gap (#443)
  ([#447](https://github.com/liatrio-labs/claude-code-gauntlet/pull/447),
  [`f2c0093`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f2c0093c2d25c5e250d2ca5f4dc2afece5d53474))

- Review round 1 for host path disclosure
  ([#447](https://github.com/liatrio-labs/claude-code-gauntlet/pull/447),
  [`f2c0093`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f2c0093c2d25c5e250d2ca5f4dc2afece5d53474))

- Review round 2 for host path disclosure
  ([#447](https://github.com/liatrio-labs/claude-code-gauntlet/pull/447),
  [`f2c0093`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f2c0093c2d25c5e250d2ca5f4dc2afece5d53474))

### Chores

- Drop the unused AGENT_LABELS import from stages.js
  ([#447](https://github.com/liatrio-labs/claude-code-gauntlet/pull/447),
  [`f2c0093`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f2c0093c2d25c5e250d2ca5f4dc2afece5d53474))


## v3.42.15 (2026-10-01)

### Bug Fixes

- Anchor GitLab inline comments when glab prints git-style diff headers (#442)
  ([#445](https://github.com/liatrio-labs/claude-code-gauntlet/pull/445),
  [`f06041b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f06041b7d02e9e721566a46629b4d85bb1f86986))


## v3.42.14 (2026-09-30)

### Bug Fixes

- Allowlist finding path characters, share one finding-list table, and fence repoRoot out of every
  output ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))

- Close the last path-normalization edges and report rewrites and drops on the right channels
  ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))

- Keep finding path fields repo-relative from discovery to delivery (#441)
  ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))

- Keep host paths out of warnings and sanitize every replayed finding field
  ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))

- Normalize every path-array finding field, keep location suffixes, and rewrite legacy consolidation
  keys ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))

- Normalize finding paths once at discover entry against a path allowlist
  ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))

- Normalize only structural finding path fields, trust relative paths, and drop the text fence
  ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))

- Reject invisible characters by position, match only real URI and drive forms, and keep suffix
  normalization idempotent ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))

- Reject relative finding paths that normalize to absolute ones and drop non-finding replay entries
  ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))

- Turn absolute finding paths under the repo root into repo-relative ones
  ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))

### Refactoring

- Give each path rule one home and one normalizer result shape
  ([#444](https://github.com/liatrio-labs/claude-code-gauntlet/pull/444),
  [`513ee0c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/513ee0c900235e7dce11fc49e3319f406c6c4166))


## v3.42.13 (2026-09-30)

### Bug Fixes

- Address the gauntlet findings on #440 (#410, #439)
  ([#440](https://github.com/liatrio-labs/claude-code-gauntlet/pull/440),
  [`1a16f37`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1a16f3779fb81bfbb230dcbba8386027cd5a842b))

- Drive the missing-git test through proc and correct moved-serializer comments
  ([#440](https://github.com/liatrio-labs/claude-code-gauntlet/pull/440),
  [`1a16f37`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1a16f3779fb81bfbb230dcbba8386027cd5a842b))

- Keep proc errors and lookups honest and pin migrated caller mappings (#410, #439)
  ([#440](https://github.com/liatrio-labs/claude-code-gauntlet/pull/440),
  [`1a16f37`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1a16f3779fb81bfbb230dcbba8386027cd5a842b))

- Make proc tests platform-honest and anchor Windows lookups
  ([#440](https://github.com/liatrio-labs/claude-code-gauntlet/pull/440),
  [`1a16f37`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1a16f3779fb81bfbb230dcbba8386027cd5a842b))

### Refactoring

- Give file I/O and commands one home each, and omit proofs the encoder cannot nest (#410, #439,
  #353, #355) ([#440](https://github.com/liatrio-labs/claude-code-gauntlet/pull/440),
  [`1a16f37`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1a16f3779fb81bfbb230dcbba8386027cd5a842b))

- Move JS-reproducible JSON into jsjson and give file I/O one home (#410, #439)
  ([#440](https://github.com/liatrio-labs/claude-code-gauntlet/pull/440),
  [`1a16f37`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1a16f3779fb81bfbb230dcbba8386027cd5a842b))

- Run commands through gauntlet.proc and guard symlink tests by capability (#410, #353, #355)
  ([#440](https://github.com/liatrio-labs/claude-code-gauntlet/pull/440),
  [`1a16f37`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1a16f3779fb81bfbb230dcbba8386027cd5a842b))

### Testing

- Compare proc's resolved paths platform-neutrally
  ([#440](https://github.com/liatrio-labs/claude-code-gauntlet/pull/440),
  [`1a16f37`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1a16f3779fb81bfbb230dcbba8386027cd5a842b))

- Import the assembler one way in its recursion test
  ([#440](https://github.com/liatrio-labs/claude-code-gauntlet/pull/440),
  [`1a16f37`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1a16f3779fb81bfbb230dcbba8386027cd5a842b))


## v3.42.12 (2026-09-29)

### Bug Fixes

- Address round-1 review of the key-order change
  ([#438](https://github.com/liatrio-labs/claude-code-gauntlet/pull/438),
  [`1759760`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1759760fd16204d49d48e8b4d087f7eb7cac8576))

- Order integer-like keys as JSON.stringify does and name each delta list's source (#435, #437)
  ([#438](https://github.com/liatrio-labs/claude-code-gauntlet/pull/438),
  [`1759760`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1759760fd16204d49d48e8b4d087f7eb7cac8576))

### Testing

- Pin the empty-string key in the key-order vector
  ([#438](https://github.com/liatrio-labs/claude-code-gauntlet/pull/438),
  [`1759760`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1759760fd16204d49d48e8b4d087f7eb7cac8576))

- Pin the round-2 key-order and key-type survivors
  ([#438](https://github.com/liatrio-labs/claude-code-gauntlet/pull/438),
  [`1759760`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1759760fd16204d49d48e8b4d087f7eb7cac8576))


## v3.42.11 (2026-09-29)

### Bug Fixes

- Address gauntlet findings on #436
  ([#436](https://github.com/liatrio-labs/claude-code-gauntlet/pull/436),
  [`41c6067`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/41c6067a31c615c6c3080020cd0a7cf382a3901b))

- Address round-1 review of the #409 registry build
  ([#436](https://github.com/liatrio-labs/claude-code-gauntlet/pull/436),
  [`41c6067`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/41c6067a31c615c6c3080020cd0a7cf382a3901b))

- Address round-2 review of the #409 registry build
  ([#436](https://github.com/liatrio-labs/claude-code-gauntlet/pull/436),
  [`41c6067`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/41c6067a31c615c6c3080020cd0a7cf382a3901b))

### Refactoring

- Generate Python's cross-runtime values and pin shared algorithms with vectors
  ([#436](https://github.com/liatrio-labs/claude-code-gauntlet/pull/436),
  [`41c6067`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/41c6067a31c615c6c3080020cd0a7cf382a3901b))

- Generate Python's cross-runtime values and pin shared algorithms with vectors (#409)
  ([#436](https://github.com/liatrio-labs/claude-code-gauntlet/pull/436),
  [`41c6067`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/41c6067a31c615c6c3080020cd0a7cf382a3901b))


## v3.42.10 (2026-09-29)

### Bug Fixes

- Close the #408 review gaps in build tests and import parsing
  ([#434](https://github.com/liatrio-labs/claude-code-gauntlet/pull/434),
  [`b7cca83`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b7cca83bf20c295ac5627e7317a0d66931eb655e))

- Give the unstrippable single-import case its own reason and test
  ([#434](https://github.com/liatrio-labs/claude-code-gauntlet/pull/434),
  [`b7cca83`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b7cca83bf20c295ac5627e7317a0d66931eb655e))

### Refactoring

- Address the gauntlet lows on #408
  ([#434](https://github.com/liatrio-labs/claude-code-gauntlet/pull/434),
  [`b7cca83`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b7cca83bf20c295ac5627e7317a0d66931eb655e))

- Derive the workflow bundle order from its imports
  ([#434](https://github.com/liatrio-labs/claude-code-gauntlet/pull/434),
  [`b7cca83`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b7cca83bf20c295ac5627e7317a0d66931eb655e))

- Derive the workflow bundle order from its imports (#408)
  ([#434](https://github.com/liatrio-labs/claude-code-gauntlet/pull/434),
  [`b7cca83`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b7cca83bf20c295ac5627e7317a0d66931eb655e))


## v3.42.9 (2026-09-29)

### Bug Fixes

- Run Ruff for the import ban and correct two stale module references
  ([#433](https://github.com/liatrio-labs/claude-code-gauntlet/pull/433),
  [`11d380c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/11d380cf8450674f52aa102d7177c0297d5f904a))

- Run Ruff for the import ban and correct two stale module references (#432)
  ([#433](https://github.com/liatrio-labs/claude-code-gauntlet/pull/433),
  [`11d380c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/11d380cf8450674f52aa102d7177c0297d5f904a))

### Documentation

- Name the Ruff twin pin and the dev-group install
  ([#433](https://github.com/liatrio-labs/claude-code-gauntlet/pull/433),
  [`11d380c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/11d380cf8450674f52aa102d7177c0297d5f904a))


## v3.42.8 (2026-09-28)

### Bug Fixes

- Make the CLI contract host-independent and harden the slice 2 guards
  ([#430](https://github.com/liatrio-labs/claude-code-gauntlet/pull/430),
  [`863e2be`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/863e2bef636d6e02ba1d82ff5a3111cce4506f6d))

- Portable slice 2 guards, a compact contract table and fewer duplicate tests
  ([#430](https://github.com/liatrio-labs/claude-code-gauntlet/pull/430),
  [`863e2be`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/863e2bef636d6e02ba1d82ff5a3111cce4506f6d))

- Restore converted-command docstrings and fix stale path references
  ([#430](https://github.com/liatrio-labs/claude-code-gauntlet/pull/430),
  [`863e2be`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/863e2bef636d6e02ba1d82ff5a3111cce4506f6d))

- Retarget remaining moved-symbol references and check TID251 is selected
  ([#430](https://github.com/liatrio-labs/claude-code-gauntlet/pull/430),
  [`863e2be`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/863e2bef636d6e02ba1d82ff5a3111cce4506f6d))

### Refactoring

- Move the scripts into one gauntlet package behind entry files
  ([#430](https://github.com/liatrio-labs/claude-code-gauntlet/pull/430),
  [`863e2be`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/863e2bef636d6e02ba1d82ff5a3111cce4506f6d))


## v3.42.7 (2026-09-28)

### Bug Fixes

- Pin gauntlet agents to Opus 5.5 and Sonnet 5.5
  ([#429](https://github.com/liatrio-labs/claude-code-gauntlet/pull/429),
  [`18d497a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/18d497a4873b31c1096a67f3f0e69c50d7f2f2fe))

### Chores

- **deps**: Bump the actions group with 2 updates
  ([#405](https://github.com/liatrio-labs/claude-code-gauntlet/pull/405),
  [`f3946f7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f3946f73e18eeecd2bae0c24a678cb8e1c48b886))

### Continuous Integration

- Lower the Python coverage floor to 93.7
  ([#429](https://github.com/liatrio-labs/claude-code-gauntlet/pull/429),
  [`18d497a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/18d497a4873b31c1096a67f3f0e69c50d7f2f2fe))


## v3.42.6 (2026-09-28)

### Bug Fixes

- Address review round 1 on the twin retirement
  ([#427](https://github.com/liatrio-labs/claude-code-gauntlet/pull/427),
  [`66ebafe`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66ebafebd1ec7ab5cbaeb43e2515e69619d5e5c0))

- Address the gauntlet review of #427
  ([#427](https://github.com/liatrio-labs/claude-code-gauntlet/pull/427),
  [`66ebafe`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66ebafebd1ec7ab5cbaeb43e2515e69619d5e5c0))

### Chores

- Group related roadmap items and clean touched files in /next-issue
  ([#403](https://github.com/liatrio-labs/claude-code-gauntlet/pull/403),
  [`a9963c4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a9963c431379893cb2eee6ad549d8fc417188d09))

- Let /next-issue cleanup move logic and consolidate tests
  ([#403](https://github.com/liatrio-labs/claude-code-gauntlet/pull/403),
  [`a9963c4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a9963c431379893cb2eee6ad549d8fc417188d09))

- Raise the JS coverage floors from the #427 CI measurement
  ([#427](https://github.com/liatrio-labs/claude-code-gauntlet/pull/427),
  [`66ebafe`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66ebafebd1ec7ab5cbaeb43e2515e69619d5e5c0))

- Route oversized cleanup through the out-of-scope rule
  ([#403](https://github.com/liatrio-labs/claude-code-gauntlet/pull/403),
  [`a9963c4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a9963c431379893cb2eee6ad549d8fc417188d09))

### Refactoring

- Retire the Python twins of the JavaScript finding transforms
  ([#427](https://github.com/liatrio-labs/claude-code-gauntlet/pull/427),
  [`66ebafe`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66ebafebd1ec7ab5cbaeb43e2515e69619d5e5c0))

- Retire the Python twins of the JavaScript finding transforms (#406)
  ([#427](https://github.com/liatrio-labs/claude-code-gauntlet/pull/427),
  [`66ebafe`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66ebafebd1ec7ab5cbaeb43e2515e69619d5e5c0))

### Testing

- Make the finding-transform goldens JavaScript-owned
  ([#427](https://github.com/liatrio-labs/claude-code-gauntlet/pull/427),
  [`66ebafe`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66ebafebd1ec7ab5cbaeb43e2515e69619d5e5c0))

- Port the Python twin tests' behaviour into JavaScript tables
  ([#427](https://github.com/liatrio-labs/claude-code-gauntlet/pull/427),
  [`66ebafe`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66ebafebd1ec7ab5cbaeb43e2515e69619d5e5c0))

- Scan regex literals after arrows and prefix keywords
  ([#427](https://github.com/liatrio-labs/claude-code-gauntlet/pull/427),
  [`66ebafe`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66ebafebd1ec7ab5cbaeb43e2515e69619d5e5c0))

- Split the parity harness into goldens and verify-wire tests
  ([#427](https://github.com/liatrio-labs/claude-code-gauntlet/pull/427),
  [`66ebafe`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66ebafebd1ec7ab5cbaeb43e2515e69619d5e5c0))


## v3.42.5 (2026-09-28)

### Bug Fixes

- Address the gauntlet's two below-threshold notes
  ([#402](https://github.com/liatrio-labs/claude-code-gauntlet/pull/402),
  [`e73876c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e73876c342bb0e9a194f440be244d5f117e36ffa))

- Carry the run nonce in the triage heredoc delimiter
  ([#402](https://github.com/liatrio-labs/claude-code-gauntlet/pull/402),
  [`e73876c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e73876c342bb0e9a194f440be244d5f117e36ffa))

- Write the shared agent context with a script
  ([#402](https://github.com/liatrio-labs/claude-code-gauntlet/pull/402),
  [`e73876c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e73876c342bb0e9a194f440be244d5f117e36ffa))

- Write the shared agent context with a script (#395)
  ([#402](https://github.com/liatrio-labs/claude-code-gauntlet/pull/402),
  [`e73876c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e73876c342bb0e9a194f440be244d5f117e36ffa))

### Testing

- Pin the triage bytes in the heredoc delimiter test
  ([#402](https://github.com/liatrio-labs/claude-code-gauntlet/pull/402),
  [`e73876c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e73876c342bb0e9a194f440be244d5f117e36ffa))


## v3.42.4 (2026-09-28)

### Bug Fixes

- Pass the output directory to Phase 2 scripts as argv
  ([#397](https://github.com/liatrio-labs/claude-code-gauntlet/pull/397),
  [`4da9cdc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4da9cdcea5286e23093e0fe10e9287f9ca6b0edd))

- Pass the output directory to Phase 2 scripts as argv (#394)
  ([#397](https://github.com/liatrio-labs/claude-code-gauntlet/pull/397),
  [`4da9cdc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4da9cdcea5286e23093e0fe10e9287f9ca6b0edd))

- Use the in-call SHA for local truncation and harden the checks
  ([#397](https://github.com/liatrio-labs/claude-code-gauntlet/pull/397),
  [`4da9cdc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4da9cdcea5286e23093e0fe10e9287f9ca6b0edd))

### Refactoring

- Share the one-line CLI error path and report partial truncation
  ([#397](https://github.com/liatrio-labs/claude-code-gauntlet/pull/397),
  [`4da9cdc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4da9cdcea5286e23093e0fe10e9287f9ca6b0edd))

### Testing

- Self-test the placeholder guard and pin GitLab multi-file counts
  ([#397](https://github.com/liatrio-labs/claude-code-gauntlet/pull/397),
  [`4da9cdc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4da9cdcea5286e23093e0fe10e9287f9ca6b0edd))


## v3.42.3 (2026-09-26)

### Bug Fixes

- Glob the output directory as a literal root in the skill
  ([#393](https://github.com/liatrio-labs/claude-code-gauntlet/pull/393),
  [`c974ac7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c974ac7949e72016e0dbb5a4814ff2aaf4ebeb02))

- Glob the output directory as a literal root in the skill (#392)
  ([#393](https://github.com/liatrio-labs/claude-code-gauntlet/pull/393),
  [`c974ac7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c974ac7949e72016e0dbb5a4814ff2aaf4ebeb02))

### Refactoring

- Make the artifact template mapping read-only
  ([#393](https://github.com/liatrio-labs/claude-code-gauntlet/pull/393),
  [`c974ac7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c974ac7949e72016e0dbb5a4814ff2aaf4ebeb02))

### Testing

- Catch the joined output_dir glob form and name exit 5's Phase 8 branch
  ([#393](https://github.com/liatrio-labs/claude-code-gauntlet/pull/393),
  [`c974ac7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c974ac7949e72016e0dbb5a4814ff2aaf4ebeb02))


## v3.42.2 (2026-09-26)

### Bug Fixes

- Glob task-output roots as literal directories
  ([#391](https://github.com/liatrio-labs/claude-code-gauntlet/pull/391),
  [`0ec8af9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0ec8af9ae061d6457bd0b4b23b4b14d93c347d61))

- Glob task-output roots as literal directories (#383)
  ([#391](https://github.com/liatrio-labs/claude-code-gauntlet/pull/391),
  [`0ec8af9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0ec8af9ae061d6457bd0b4b23b4b14d93c347d61))

### Refactoring

- Build the task-id pattern once in resolve_target
  ([#391](https://github.com/liatrio-labs/claude-code-gauntlet/pull/391),
  [`0ec8af9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0ec8af9ae061d6457bd0b4b23b4b14d93c347d61))

### Testing

- Address review findings on the hermetic temp and git env mechanism
  ([#390](https://github.com/liatrio-labs/claude-code-gauntlet/pull/390),
  [`7bab328`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7bab3286dbc85be29689ed389eabef1c661ced60))

- Make both suites hermetic to the temp location and git env
  ([#390](https://github.com/liatrio-labs/claude-code-gauntlet/pull/390),
  [`7bab328`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7bab3286dbc85be29689ed389eabef1c661ced60))

- Make both suites hermetic to the temp location and git env (#380)
  ([#390](https://github.com/liatrio-labs/claude-code-gauntlet/pull/390),
  [`7bab328`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7bab3286dbc85be29689ed389eabef1c661ced60))

- Pin conftest teardown and bound its git call
  ([#390](https://github.com/liatrio-labs/claude-code-gauntlet/pull/390),
  [`7bab328`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7bab3286dbc85be29689ed389eabef1c661ced60))

- Route the isolation guard's git calls through one helper
  ([#390](https://github.com/liatrio-labs/claude-code-gauntlet/pull/390),
  [`7bab328`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7bab3286dbc85be29689ed389eabef1c661ced60))

- Share the task-output fixture and add a positive control
  ([#391](https://github.com/liatrio-labs/claude-code-gauntlet/pull/391),
  [`0ec8af9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0ec8af9ae061d6457bd0b4b23b4b14d93c347d61))


## v3.42.1 (2026-09-25)

### Bug Fixes

- Escape GitLab quick-action and multiline-quote lines in posted prose (#377)
  ([#382](https://github.com/liatrio-labs/claude-code-gauntlet/pull/382),
  [`42a6177`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/42a6177852e294606a6a9f9fb5ea5b0b31427d50))

### Testing

- Record GitLab render probes beside the GitHub probes (#368)
  ([#379](https://github.com/liatrio-labs/claude-code-gauntlet/pull/379),
  [`bbed5aa`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/bbed5aaf3269d9b83af0412a6912c2a1d3b4b1d4))


## v3.42.0 (2026-09-24)

### Bug Fixes

- Apply one outbound text contract to every posted field (#363)
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

- Make the outbound lexer fail safe against GitHub's parser
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

- Neutralize dangerous characters whatever the inline lexer decides
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

- Pair code spans only on equal-length runs, with no escapes inside a span
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

- Remove sanitizer code the outbound contract orphaned and test permalink suppression
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

- Run tests with node from PATH and give JS comment removal its own loop
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

- Trust no fences in blockquoted cited rules and close review gaps
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

### Chores

- Add a /next-issue project skill for roadmap sessions
  ([#367](https://github.com/liatrio-labs/claude-code-gauntlet/pull/367),
  [`c76a8ef`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c76a8ef0926cc60282fdee7c48fcdd13cb1451d2))

- Gate paid bench runs and the merge on the maintainer's approval
  ([#367](https://github.com/liatrio-labs/claude-code-gauntlet/pull/367),
  [`c76a8ef`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c76a8ef0926cc60282fdee7c48fcdd13cb1451d2))

### Features

- Apply one outbound text contract to every posted field
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

### Testing

- Add mutation-lens regressions for span width, split credentials, table pipes and non-string titles
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

- Compare recorded findings as plain dicts
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

- Record GitHub renders for the changed outbound fixture rows
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

- Record GitHub renders for the new outbound fixture rows
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))

- Specify the outbound text contract with failing tests
  ([#376](https://github.com/liatrio-labs/claude-code-gauntlet/pull/376),
  [`820340d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/820340d598cc1e80ce03f30cd154f0c2b9c1069c))


## v3.41.3 (2026-09-23)

### Bug Fixes

- Bound the summary index and harden the footer check
  ([#366](https://github.com/liatrio-labs/claude-code-gauntlet/pull/366),
  [`047bd02`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/047bd02d65cda8955c397a50da82f87aba8b5f62))

- Lead the summary comment with the outcome and locate the findings
  ([#366](https://github.com/liatrio-labs/claude-code-gauntlet/pull/366),
  [`047bd02`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/047bd02d65cda8955c397a50da82f87aba8b5f62))

- Lead the summary comment with the outcome and locate the findings (#362)
  ([#366](https://github.com/liatrio-labs/claude-code-gauntlet/pull/366),
  [`047bd02`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/047bd02d65cda8955c397a50da82f87aba8b5f62))

### Testing

- Mask fenced code blocks in the register-citation resolver (#348)
  ([#361](https://github.com/liatrio-labs/claude-code-gauntlet/pull/361),
  [`da14d40`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/da14d4094385c1c792461871eeee5a18e053f194))

- Pin the summary index length cut and the footer-line whitespace rule
  ([#366](https://github.com/liatrio-labs/claude-code-gauntlet/pull/366),
  [`047bd02`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/047bd02d65cda8955c397a50da82f87aba8b5f62))


## v3.41.2 (2026-09-23)

### Bug Fixes

- Declare UTF-8 at every implicit text-mode call site
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

- Port POSIX-only paths and tests to Windows
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

- Refuse non-UTF-8 label input by name instead of raising
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

- Run the pytest suite on Windows (UTF-8 text boundary, LF, POSIX ports) (#349)
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

- Scripts write UTF-8 with LF to stdout and stderr on every OS
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

### Chores

- **deps**: Bump github/codeql-action/upload-sarif in the actions group
  ([#350](https://github.com/liatrio-labs/claude-code-gauntlet/pull/350),
  [`bbabd37`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/bbabd376f3d28e9608fc1b7bcc5f4635129f560f))

### Testing

- Address the final Fable and Astra reviews of #356
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

- Close guard gaps and pin every entry-point trigger and stream setting
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

- Derive suffix-map value rows and tighten the witness tie
  ([#347](https://github.com/liatrio-labs/claude-code-gauntlet/pull/347),
  [`593ec16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/593ec1649d5c3a7ae741584ed9c286b0b687177f))

- Guard every text-mode call for an explicit encoding
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

- Narrow the archive-member mode check for mypy
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

- Pin every register-resolver matching clause with a tracked fixture tree
  ([#347](https://github.com/liatrio-labs/claude-code-gauntlet/pull/347),
  [`593ec16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/593ec1649d5c3a7ae741584ed9c286b0b687177f))

- Pin every register-resolver matching clause with a tracked fixture tree (#346)
  ([#347](https://github.com/liatrio-labs/claude-code-gauntlet/pull/347),
  [`593ec16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/593ec1649d5c3a7ae741584ed9c286b0b687177f))

- Pin first-pattern-wins and the YAML comment gap; drop the inert end-of-file exclusion
  ([#347](https://github.com/liatrio-labs/claude-code-gauntlet/pull/347),
  [`593ec16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/593ec1649d5c3a7ae741584ed9c286b0b687177f))

- Pin the class delimiter arms and declare each fixture's kinds
  ([#347](https://github.com/liatrio-labs/claude-code-gauntlet/pull/347),
  [`593ec16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/593ec1649d5c3a7ae741584ed9c286b0b687177f))

- Pin the heading branch's Markdown-suffix gate in the resolver test
  ([#347](https://github.com/liatrio-labs/claude-code-gauntlet/pull/347),
  [`593ec16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/593ec1649d5c3a7ae741584ed9c286b0b687177f))

- Pin the title gate's mjs arm, paired delimiters, tab gaps and the heading witness index
  ([#347](https://github.com/liatrio-labs/claude-code-gauntlet/pull/347),
  [`593ec16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/593ec1649d5c3a7ae741584ed9c286b0b687177f))

- Pin the Windows CI job, the temp-root fallback and a bounded FIFO check
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

- Reuse the parsed citation path in the resolver test
  ([#347](https://github.com/liatrio-labs/claude-code-gauntlet/pull/347),
  [`593ec16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/593ec1649d5c3a7ae741584ed9c286b0b687177f))

- Share entry-point facts and pin the last guard and CLI gaps
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))

- Split a two-claim comment in the resolver test
  ([#347](https://github.com/liatrio-labs/claude-code-gauntlet/pull/347),
  [`593ec16`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/593ec1649d5c3a7ae741584ed9c286b0b687177f))

- Type the text-I/O guard's rule table for mypy
  ([#356](https://github.com/liatrio-labs/claude-code-gauntlet/pull/356),
  [`9c3699c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9c3699cfab2b2b6d841c90430a61aadfa8f26907))


## v3.41.1 (2026-09-16)

### Bug Fixes

- Reject escaped surrogate pairs and cite register symbols a test resolves (#329, #330)
  ([#345](https://github.com/liatrio-labs/claude-code-gauntlet/pull/345),
  [`72ae060`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72ae060b4b938aeb30aa03524a5958b72bf7429f))

- **verify**: Reject an escaped surrogate pair the encoder never emits
  ([#345](https://github.com/liatrio-labs/claude-code-gauntlet/pull/345),
  [`72ae060`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72ae060b4b938aeb30aa03524a5958b72bf7429f))

### Documentation

- **register**: Cite a test method through its class; drop dead resolver bookkeeping
  ([#345](https://github.com/liatrio-labs/claude-code-gauntlet/pull/345),
  [`72ae060`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72ae060b4b938aeb30aa03524a5958b72bf7429f))

- **register**: Cite each location once and restore base prose wording
  ([#345](https://github.com/liatrio-labs/claude-code-gauntlet/pull/345),
  [`72ae060`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72ae060b4b938aeb30aa03524a5958b72bf7429f))

- **register**: Cite every symbol beside a file, pin the scan and cursor rules
  ([#345](https://github.com/liatrio-labs/claude-code-gauntlet/pull/345),
  [`72ae060`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72ae060b4b938aeb30aa03524a5958b72bf7429f))

- **register**: Cite symbols a test resolves instead of line numbers
  ([#345](https://github.com/liatrio-labs/claude-code-gauntlet/pull/345),
  [`72ae060`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72ae060b4b938aeb30aa03524a5958b72bf7429f))

- **register**: Distinguish same-symbol pair sides and narrow the plain-text scan
  ([#345](https://github.com/liatrio-labs/claude-code-gauntlet/pull/345),
  [`72ae060`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72ae060b4b938aeb30aa03524a5958b72bf7429f))

### Testing

- **register**: Assert every citation rejection branch and drop a dead parameter
  ([#345](https://github.com/liatrio-labs/claude-code-gauntlet/pull/345),
  [`72ae060`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72ae060b4b938aeb30aa03524a5958b72bf7429f))


## v3.41.0 (2026-09-16)

### Bug Fixes

- Derive review_md from REVIEW.md discovery (#289, #290)
  ([#341](https://github.com/liatrio-labs/claude-code-gauntlet/pull/341),
  [`7361fe5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7361fe5a6553e54795090b00e281d579a418410b))

### Documentation

- Use path::symbol reference in report_severity docstring
  ([#340](https://github.com/liatrio-labs/claude-code-gauntlet/pull/340),
  [`2ceda32`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2ceda329a523fc4e02d04223c244c0e4fd426175))

### Features

- Tag REVIEW.md prose and derive the review_md receipt (#289, #290, #291)
  ([#341](https://github.com/liatrio-labs/claude-code-gauntlet/pull/341),
  [`7361fe5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7361fe5a6553e54795090b00e281d579a418410b))

- Tag REVIEW.md prose with its source path
  ([#341](https://github.com/liatrio-labs/claude-code-gauntlet/pull/341),
  [`7361fe5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7361fe5a6553e54795090b00e281d579a418410b))

### Refactoring

- Share resolver JS trim alphabet
  ([#340](https://github.com/liatrio-labs/claude-code-gauntlet/pull/340),
  [`2ceda32`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2ceda329a523fc4e02d04223c244c0e4fd426175))

- Share resolver JS trim alphabet (#339)
  ([#340](https://github.com/liatrio-labs/claude-code-gauntlet/pull/340),
  [`2ceda32`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2ceda329a523fc4e02d04223c244c0e4fd426175))

- Use isPlainObject and drop nested ternary
  ([#341](https://github.com/liatrio-labs/claude-code-gauntlet/pull/341),
  [`7361fe5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7361fe5a6553e54795090b00e281d579a418410b))

### Testing

- Address CodeQL notes on the collector tests
  ([#341](https://github.com/liatrio-labs/claude-code-gauntlet/pull/341),
  [`7361fe5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7361fe5a6553e54795090b00e281d579a418410b))


## v3.40.4 (2026-09-15)

### Bug Fixes

- Bound severity labels in rendered fix tasks
  ([#338](https://github.com/liatrio-labs/claude-code-gauntlet/pull/338),
  [`cfc2658`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cfc2658b89f7c6037d7166620f537511d60753fc))

- Bound severity labels in rendered fix tasks (#336)
  ([#338](https://github.com/liatrio-labs/claude-code-gauntlet/pull/338),
  [`cfc2658`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cfc2658b89f7c6037d7166620f537511d60753fc))

### Chores

- **deps**: Bump the actions group with 2 updates
  ([#332](https://github.com/liatrio-labs/claude-code-gauntlet/pull/332),
  [`49c42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/49c42b424bbb089df86999820cffefa8194acf95))

### Testing

- **fix-tasks**: Pin the generated map read, narrow a test name, dedupe
  ([#338](https://github.com/liatrio-labs/claude-code-gauntlet/pull/338),
  [`cfc2658`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cfc2658b89f7c6037d7166620f537511d60753fc))

- **fix-tasks**: Rebind the generated map in the renderer pin; cite the seam
  ([#338](https://github.com/liatrio-labs/claude-code-gauntlet/pull/338),
  [`cfc2658`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cfc2658b89f7c6037d7166620f537511d60753fc))


## v3.40.3 (2026-09-15)

### Bug Fixes

- Preserve finding markers and normalize severity labels (#334, #335)
  ([#337](https://github.com/liatrio-labs/claude-code-gauntlet/pull/337),
  [`4028d2d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4028d2d9fcd3a54b2a35a23ef0460e7b91e7c02b))

- **marker**: Scan every finding marker so large groups survive rerun
  ([#337](https://github.com/liatrio-labs/claude-code-gauntlet/pull/337),
  [`4028d2d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4028d2d9fcd3a54b2a35a23ef0460e7b91e7c02b))

- **post**: Normalize the inline heading severity to the renderer's closed set
  ([#337](https://github.com/liatrio-labs/claude-code-gauntlet/pull/337),
  [`4028d2d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4028d2d9fcd3a54b2a35a23ef0460e7b91e7c02b))

### Continuous Integration

- Ratchet the JS function coverage floor to 97.7 (#337 measured 98.62)
  ([#337](https://github.com/liatrio-labs/claude-code-gauntlet/pull/337),
  [`4028d2d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4028d2d9fcd3a54b2a35a23ef0460e7b91e7c02b))

### Documentation

- **post**: Qualify the key-material byte-equality claim (review)
  ([#337](https://github.com/liatrio-labs/claude-code-gauntlet/pull/337),
  [`4028d2d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4028d2d9fcd3a54b2a35a23ef0460e7b91e7c02b))

### Testing

- **marker**: Size large-group fixtures by literal and pin the unanchored member (review)
  ([#337](https://github.com/liatrio-labs/claude-code-gauntlet/pull/337),
  [`4028d2d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4028d2d9fcd3a54b2a35a23ef0460e7b91e7c02b))

- **post**: Pin the emoji fallback seam and render the oversized case once (review)
  ([#337](https://github.com/liatrio-labs/claude-code-gauntlet/pull/337),
  [`4028d2d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4028d2d9fcd3a54b2a35a23ef0460e7b91e7c02b))

- **post**: Pin the whole JS-trim alphabet against live Node (review)
  ([#337](https://github.com/liatrio-labs/claude-code-gauntlet/pull/337),
  [`4028d2d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4028d2d9fcd3a54b2a35a23ef0460e7b91e7c02b))


## v3.40.2 (2026-09-14)

### Bug Fixes

- Bound review comments, normalize severities, and close folded fences (#326, #327, #328)
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

- **delivery**: Enforce per-comment body limits in the review posters
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

- **delivery**: Re-cut comment openers after every fold retreat and pin the poster contracts
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

- **delivery**: Report a fold only for a discussion that reaches the wire (#326, #327, #328)
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

- **report**: Close code fences by CommonMark rules when folding prose
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

- **report**: Count falsy non-string severities as low in the dimensions table
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

- **report**: Normalize finding severity to a closed set before rendering
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

- **report**: Trim edge line endings before the severity lookup and make the table total
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

### Code Style

- **tests**: Reflow the fold retreat tests to the formatter's width
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

### Testing

- **delivery**: Drive the unanchored note over-limit path end to end and refresh two docstrings
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

- **report**: Pin the fence character rule and resolve the fixture from the module
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))

- **report**: Pin the fold retreat loop and every line ending
  ([#333](https://github.com/liatrio-labs/claude-code-gauntlet/pull/333),
  [`f9c73f3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f9c73f3d4d6f681f9f7589ee97db30459351d6e3))


## v3.40.1 (2026-09-12)

### Bug Fixes

- **verify**: Prove the slice-input token itself, decline sorted keys
  ([#331](https://github.com/liatrio-labs/claude-code-gauntlet/pull/331),
  [`6d07dbf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6d07dbf1832f4a933991ac933e98dc7fcf464006))

- **verify**: Prove the slice-input token itself, decline sorted keys (#172)
  ([#331](https://github.com/liatrio-labs/claude-code-gauntlet/pull/331),
  [`6d07dbf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6d07dbf1832f4a933991ac933e98dc7fcf464006))

### Chores

- **ci**: Ratchet bench and JS branch floors, name the probe's skip
  ([#331](https://github.com/liatrio-labs/claude-code-gauntlet/pull/331),
  [`6d07dbf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6d07dbf1832f4a933991ac933e98dc7fcf464006))

### Documentation

- **verify**: Carry inline_checksum into the three receipt shape summaries
  ([#331](https://github.com/liatrio-labs/claude-code-gauntlet/pull/331),
  [`6d07dbf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6d07dbf1832f4a933991ac933e98dc7fcf464006))


## v3.40.0 (2026-09-11)

### Features

- **delivery**: Bound the composed summary comment with a per-platform byte budget (#324)
  ([#325](https://github.com/liatrio-labs/claude-code-gauntlet/pull/325),
  [`f4fbd91`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f4fbd91764a6ce26bbfbf254fc9fd24b4c51652c))


## v3.39.0 (2026-09-11)

### Bug Fixes

- **report**: Normalize CR before the code-owned heading rename; state the summary bound
  ([#323](https://github.com/liatrio-labs/claude-code-gauntlet/pull/323),
  [`8a5df92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8a5df92977dd84a1f3e006553efde3011d02831f))

### Features

- **delivery**: Derive the summary comment body from the report Summary
  ([#323](https://github.com/liatrio-labs/claude-code-gauntlet/pull/323),
  [`8a5df92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8a5df92977dd84a1f3e006553efde3011d02831f))

- **delivery**: Derive the summary comment body from the report Summary (#279)
  ([#323](https://github.com/liatrio-labs/claude-code-gauntlet/pull/323),
  [`8a5df92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8a5df92977dd84a1f3e006553efde3011d02831f))

### Testing

- **report**: Name the mutation for the CR normalization pin
  ([#323](https://github.com/liatrio-labs/claude-code-gauntlet/pull/323),
  [`8a5df92`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8a5df92977dd84a1f3e006553efde3011d02831f))


## v3.38.0 (2026-09-11)

### Bug Fixes

- **report**: Fence order oracle, seven-key wrapper prose, original repo error string
  ([#322](https://github.com/liatrio-labs/claude-code-gauntlet/pull/322),
  [`ac7f412`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ac7f41292b1e84d5a130e4ee5f1f4687b4f937ee))

### Chores

- **generator**: Explicit concatenation for the producer command line
  ([#322](https://github.com/liatrio-labs/claude-code-gauntlet/pull/322),
  [`ac7f412`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ac7f41292b1e84d5a130e4ee5f1f4687b4f937ee))

### Features

- **report**: Platform permalinks through the args waist and per-field display folds (#278, #281)
  ([#322](https://github.com/liatrio-labs/claude-code-gauntlet/pull/322),
  [`ac7f412`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ac7f41292b1e84d5a130e4ee5f1f4687b4f937ee))


## v3.37.1 (2026-09-11)

### Bug Fixes

- **bench**: Drop the report G3 carrier and make profiler stage rules data (#280, #282)
  ([#321](https://github.com/liatrio-labs/claude-code-gauntlet/pull/321),
  [`a3d44ba`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a3d44ba3d0ac4c03b2bef2d1cdc6c89ad1bf4313))

- **marker**: Remove the reserved findings slot from the review marker
  ([#320](https://github.com/liatrio-labs/claude-code-gauntlet/pull/320),
  [`a405128`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a405128941128529d54e3bad06e4e901d9414d99))

- **marker**: Remove the reserved findings slot from the review marker (#277)
  ([#320](https://github.com/liatrio-labs/claude-code-gauntlet/pull/320),
  [`a405128`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a405128941128529d54e3bad06e4e901d9414d99))

### Testing

- **bench**: Compare current-era profiler rows field-for-field; carrier docs as rules
  ([#321](https://github.com/liatrio-labs/claude-code-gauntlet/pull/321),
  [`a3d44ba`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a3d44ba3d0ac4c03b2bef2d1cdc6c89ad1bf4313))

- **marker**: Pin the removed findings parameter by signature
  ([#320](https://github.com/liatrio-labs/claude-code-gauntlet/pull/320),
  [`a405128`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a405128941128529d54e3bad06e4e901d9414d99))

- **marker**: Pin the removed parameter by signature only
  ([#320](https://github.com/liatrio-labs/claude-code-gauntlet/pull/320),
  [`a405128`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a405128941128529d54e3bad06e4e901d9414d99))


## v3.37.0 (2026-09-10)

### Bug Fixes

- **args**: Cap presence arm yields to the shape error; receipt refusal drops the omit hint
  ([#319](https://github.com/liatrio-labs/claude-code-gauntlet/pull/319),
  [`1b19bfd`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1b19bfdf1d494ebb8888447e66b75e7f2bef3817))

### Features

- **args**: Registry-driven waist lockstep and scopeAnswer presence rule (#315, #316)
  ([#319](https://github.com/liatrio-labs/claude-code-gauntlet/pull/319),
  [`1b19bfd`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1b19bfdf1d494ebb8888447e66b75e7f2bef3817))

### Refactoring

- **args**: ReceiptEntryForKey helper; widen the phase2 scopeAnswer refusal note; T315/T316 test ids
  ([#319](https://github.com/liatrio-labs/claude-code-gauntlet/pull/319),
  [`1b19bfd`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1b19bfdf1d494ebb8888447e66b75e7f2bef3817))

### Testing

- **args**: Exercise the unknown deriveWhen guard through derivation; name T10's mutation
  ([#319](https://github.com/liatrio-labs/claude-code-gauntlet/pull/319),
  [`1b19bfd`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1b19bfdf1d494ebb8888447e66b75e7f2bef3817))


## v3.36.0 (2026-09-10)

### Bug Fixes

- **lint**: Derive the generator's Python inputs; pin every setup-node step to the env
  ([#318](https://github.com/liatrio-labs/claude-code-gauntlet/pull/318),
  [`887cdd7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/887cdd7927c1354e1b1b1ed3d8003dfa3a4bc908))

### Features

- **lint**: Verify generated contract fences at commit time
  ([#318](https://github.com/liatrio-labs/claude-code-gauntlet/pull/318),
  [`887cdd7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/887cdd7927c1354e1b1b1ed3d8003dfa3a4bc908))

- **lint**: Verify generated contract fences at commit time (#317)
  ([#318](https://github.com/liatrio-labs/claude-code-gauntlet/pull/318),
  [`887cdd7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/887cdd7927c1354e1b1b1ed3d8003dfa3a4bc908))

### Testing

- **lint**: Anchor the JavaScript half of the generator's declared inputs
  ([#318](https://github.com/liatrio-labs/claude-code-gauntlet/pull/318),
  [`887cdd7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/887cdd7927c1354e1b1b1ed3d8003dfa3a4bc908))


## v3.35.0 (2026-09-09)

### Features

- **registry**: Generate the derived-waist-field instructions from the knob registry (#311)
  ([#314](https://github.com/liatrio-labs/claude-code-gauntlet/pull/314),
  [`682c2b7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/682c2b7a76be1103e3a205168fafaa51556fdf89))


## v3.34.0 (2026-09-08)

### Bug Fixes

- **args**: Mode-aware resolved-key prose scan; isolate the required-root regressions per waist
  root; single headless omission rule in the skill prose
  ([#313](https://github.com/liatrio-labs/claude-code-gauntlet/pull/313),
  [`a020c41`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a020c41d2ead0c4923f5f262ece5e820aa1fb091))

### Features

- **args**: Derive reviewScope.requested from the resolved reviewed_policy for headless PR/MR
  targets; resolvedKey decides the resolver's typed map
  ([#313](https://github.com/liatrio-labs/claude-code-gauntlet/pull/313),
  [`a020c41`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a020c41d2ead0c4923f5f262ece5e820aa1fb091))

- **args**: Derive reviewScope.requested from the resolved reviewed_policy; resolvedKey decides the
  resolver's typed map (#309)
  ([#313](https://github.com/liatrio-labs/claude-code-gauntlet/pull/313),
  [`a020c41`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a020c41d2ead0c4923f5f262ece5e820aa1fb091))


## v3.33.1 (2026-09-08)

### Bug Fixes

- **bench**: Scrub ambient CODE_GAUNTLET_* pins from bench children; derive BENCH_ENV and
  EXPECTED_ECHO from the knob registry
  ([#312](https://github.com/liatrio-labs/claude-code-gauntlet/pull/312),
  [`1271c66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1271c662a8701312602bdb9d12d025ba0b5a2741))

- **bench**: Scrub ambient CODE_GAUNTLET_* pins from bench children; derive BENCH_ENV and
  EXPECTED_ECHO from the knob registry (#308)
  ([#312](https://github.com/liatrio-labs/claude-code-gauntlet/pull/312),
  [`1271c66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1271c662a8701312602bdb9d12d025ba0b5a2741))

### Refactoring

- **bench**: Reuse the argv plugin root in the fake echo instead of recomputing it
  ([#312](https://github.com/liatrio-labs/claude-code-gauntlet/pull/312),
  [`1271c66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1271c662a8701312602bdb9d12d025ba0b5a2741))

### Testing

- **bench**: Assert each pin-key guard by its own message so a deleted guard cannot pass through a
  KeyError ([#312](https://github.com/liatrio-labs/claude-code-gauntlet/pull/312),
  [`1271c66`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1271c662a8701312602bdb9d12d025ba0b5a2741))

- **resolver**: Read the expected pipeline_version from the bundle instead of a hard-coded release
  string ([#310](https://github.com/liatrio-labs/claude-code-gauntlet/pull/310),
  [`d63b8d0`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d63b8d0ad5940980a34bd34fd6de0fc88931699c))


## v3.33.0 (2026-09-08)

### Bug Fixes

- **resolver**: Drop the unused registry parameter from matches_rule; the light-scope gate row names
  the receipt entry ([#307](https://github.com/liatrio-labs/claude-code-gauntlet/pull/307),
  [`21cfce3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21cfce3d0084e7b779ec2d5d7fd5110a24b4987e))

- **resolver**: Registry-driven derive predicate, exported rule interpreter, twin-safe grammar and
  the review-round tests ([#307](https://github.com/liatrio-labs/claude-code-gauntlet/pull/307),
  [`21cfce3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21cfce3d0084e7b779ec2d5d7fd5110a24b4987e))

### Documentation

- **headless**: Trim rewritten sentences to the length rule and drop an issue citation
  ([#307](https://github.com/liatrio-labs/claude-code-gauntlet/pull/307),
  [`21cfce3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21cfce3d0084e7b779ec2d5d7fd5110a24b4987e))

- **skill**: Phase 1 resolves configuration through resolve_config.py; later gates read its typed
  result ([#307](https://github.com/liatrio-labs/claude-code-gauntlet/pull/307),
  [`21cfce3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21cfce3d0084e7b779ec2d5d7fd5110a24b4987e))

- **skill**: Restore the routed Store sentence, the headless no-prompt rule and the skip condition;
  pin the resolver call sites
  ([#307](https://github.com/liatrio-labs/claude-code-gauntlet/pull/307),
  [`21cfce3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21cfce3d0084e7b779ec2d5d7fd5110a24b4987e))

### Features

- One code-owned resolver for the resolved config; the workflow derives the typed waist from the
  receipt (#305) ([#307](https://github.com/liatrio-labs/claude-code-gauntlet/pull/307),
  [`21cfce3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21cfce3d0084e7b779ec2d5d7fd5110a24b4987e))

- **args**: Registry-driven rule data and typed-waist derivation from the config receipt
  ([#307](https://github.com/liatrio-labs/claude-code-gauntlet/pull/307),
  [`21cfce3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21cfce3d0084e7b779ec2d5d7fd5110a24b4987e))

- **scripts**: Code-owned config resolver with generated registry, receipts and env table
  ([#307](https://github.com/liatrio-labs/claude-code-gauntlet/pull/307),
  [`21cfce3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21cfce3d0084e7b779ec2d5d7fd5110a24b4987e))

### Testing

- **generator**: Skip the ruff fixed-point test when the pre-commit-pinned ruff is absent, as the
  filter generator test does ([#307](https://github.com/liatrio-labs/claude-code-gauntlet/pull/307),
  [`21cfce3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21cfce3d0084e7b779ec2d5d7fd5110a24b4987e))


## v3.32.2 (2026-09-07)

### Bug Fixes

- **skills**: Invoke the review workflow by its registered name and judge bench identity by bundle
  content ([#306](https://github.com/liatrio-labs/claude-code-gauntlet/pull/306),
  [`6d1dacb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6d1dacb4765cc999dd9318956ff73c4926e1eef1))

- **skills**: Invoke the review workflow by its registered name; bench identity by bundle content
  (#302) ([#306](https://github.com/liatrio-labs/claude-code-gauntlet/pull/306),
  [`6d1dacb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6d1dacb4765cc999dd9318956ff73c4926e1eef1))

### Code Style

- **bench**: Combine the nested with in the meta-name test
  ([#306](https://github.com/liatrio-labs/claude-code-gauntlet/pull/306),
  [`6d1dacb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6d1dacb4765cc999dd9318956ff73c4926e1eef1))

### Testing

- **bench**: Classify by-name records without a scriptPath and pin the fake writer's by-name fields
  ([#306](https://github.com/liatrio-labs/claude-code-gauntlet/pull/306),
  [`6d1dacb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6d1dacb4765cc999dd9318956ff73c4926e1eef1))

- **bench**: Make bundle hashing surrogate-safe and pin every changed identity branch
  ([#306](https://github.com/liatrio-labs/claude-code-gauntlet/pull/306),
  [`6d1dacb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6d1dacb4765cc999dd9318956ff73c4926e1eef1))

- **bench**: Pin the corrupt-record G4 fallback and an independent workflow-name oracle
  ([#306](https://github.com/liatrio-labs/claude-code-gauntlet/pull/306),
  [`6d1dacb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6d1dacb4765cc999dd9318956ff73c4926e1eef1))


## v3.32.1 (2026-09-07)

### Bug Fixes

- **args**: Accept a JSON null pr_comment_cap receipt interactively and generate the receipt
  examples ([#303](https://github.com/liatrio-labs/claude-code-gauntlet/pull/303),
  [`08ec74e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08ec74edbd32909aa6ff456d806cd737cb5bc513))

- **args**: Tolerate a JSON null pr_comment_cap receipt and generate receipt examples
  ([#303](https://github.com/liatrio-labs/claude-code-gauntlet/pull/303),
  [`08ec74e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08ec74edbd32909aa6ff456d806cd737cb5bc513))

### Testing

- **args**: Pin the nullReceipt lookup, strict null, passthrough report shape, and gap text; shrink
  the receipt oracle to synthetic knobs
  ([#303](https://github.com/liatrio-labs/claude-code-gauntlet/pull/303),
  [`08ec74e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08ec74edbd32909aa6ff456d806cd737cb5bc513))


## v3.32.0 (2026-09-07)

### Bug Fixes

- **scripts**: Address the gauntlet review on the FIX-task renderer and label cited rules by kind
  ([#301](https://github.com/liatrio-labs/claude-code-gauntlet/pull/301),
  [`ebe47ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ebe47ea2ee65076d08b203675740a5704d1d3d71))

- **scripts**: Let argparse own the missing --repo-root exit and pin the renderer's guarantees
  ([#301](https://github.com/liatrio-labs/claude-code-gauntlet/pull/301),
  [`ebe47ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ebe47ea2ee65076d08b203675740a5704d1d3d71))

### Features

- **scripts**: Render Phase 8 FIX-task payloads in code with render_fix_tasks.py
  ([#301](https://github.com/liatrio-labs/claude-code-gauntlet/pull/301),
  [`ebe47ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ebe47ea2ee65076d08b203675740a5704d1d3d71))

- **scripts**: Render Phase 8 FIX-task payloads in code with render_fix_tasks.py (#296)
  ([#301](https://github.com/liatrio-labs/claude-code-gauntlet/pull/301),
  [`ebe47ea`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ebe47ea2ee65076d08b203675740a5704d1d3d71))


## v3.31.0 (2026-09-06)

### Bug Fixes

- **convention**: Keep the contract grounding paragraph hand-authored only and pin the rule_source
  vocabulary ([#300](https://github.com/liatrio-labs/claude-code-gauntlet/pull/300),
  [`0e590b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0e590b4e4e4e2d7699bf01bf86f4c63ed32425d7))

### Chores

- **ci**: Ratchet the bench and JS branches coverage floors from the PR #300 CI measurement
  ([#300](https://github.com/liatrio-labs/claude-code-gauntlet/pull/300),
  [`0e590b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0e590b4e4e4e2d7699bf01bf86f4c63ed32425d7))

### Features

- **convention**: Carry convention grounding in a rule_source kind and label citations by kind
  ([#300](https://github.com/liatrio-labs/claude-code-gauntlet/pull/300),
  [`0e590b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0e590b4e4e4e2d7699bf01bf86f4c63ed32425d7))

- **convention**: Carry convention grounding in a rule_source kind and label citations by kind
  (#265) ([#300](https://github.com/liatrio-labs/claude-code-gauntlet/pull/300),
  [`0e590b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0e590b4e4e4e2d7699bf01bf86f4c63ed32425d7))


## v3.30.0 (2026-09-06)

### Bug Fixes

- **bench**: Derive citation globs from the awaiter's artifact set
  ([#299](https://github.com/liatrio-labs/claude-code-gauntlet/pull/299),
  [`518c066`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/518c066cb3a3b2a2619316a394fff37a53e3a597))

### Features

- **bench**: Measure claude_md_rule absence preambles as a non-gating watch axis
  ([#299](https://github.com/liatrio-labs/claude-code-gauntlet/pull/299),
  [`518c066`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/518c066cb3a3b2a2619316a394fff37a53e3a597))

- **bench**: Measure claude_md_rule absence preambles as a non-gating watch axis (#265)
  ([#299](https://github.com/liatrio-labs/claude-code-gauntlet/pull/299),
  [`518c066`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/518c066cb3a3b2a2619316a394fff37a53e3a597))

### Testing

- **bench**: Prove every absence-preamble alternative is load-bearing
  ([#299](https://github.com/liatrio-labs/claude-code-gauntlet/pull/299),
  [`518c066`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/518c066cb3a3b2a2619316a394fff37a53e3a597))


## v3.29.3 (2026-09-06)

### Bug Fixes

- **bench**: Classify the pipeline's ok:false return envelope explicitly
  ([#298](https://github.com/liatrio-labs/claude-code-gauntlet/pull/298),
  [`034168c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/034168c567443c48900665841475db175ec1e931))

- **bench**: Classify the pipeline's ok:false return envelope explicitly (#190)
  ([#298](https://github.com/liatrio-labs/claude-code-gauntlet/pull/298),
  [`034168c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/034168c567443c48900665841475db175ec1e931))

- **bench**: Read a wrapped record's args beside its scriptPath, floor 88.0
  ([#298](https://github.com/liatrio-labs/claude-code-gauntlet/pull/298),
  [`034168c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/034168c567443c48900665841475db175ec1e931))

- **skills**: Ask the Task Board question at the Phase 8 gate and name TaskCreate as the only
  creation call ([#297](https://github.com/liatrio-labs/claude-code-gauntlet/pull/297),
  [`1f72159`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1f72159fe5236f53d897c6081bf1486cf0b0d2a8))

- **skills**: Ask the Task Board question at the Phase 8 gate and name TaskCreate as the only
  creation call (#207) ([#297](https://github.com/liatrio-labs/claude-code-gauntlet/pull/297),
  [`1f72159`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1f72159fe5236f53d897c6081bf1486cf0b0d2a8))

### Chores

- **ci**: Ratchet the bench coverage floor to 87.9
  ([#298](https://github.com/liatrio-labs/claude-code-gauntlet/pull/298),
  [`034168c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/034168c567443c48900665841475db175ec1e931))

### Refactoring

- **bench**: Parse each child's Workflow records once per invocation
  ([#298](https://github.com/liatrio-labs/claude-code-gauntlet/pull/298),
  [`034168c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/034168c567443c48900665841475db175ec1e931))

### Testing

- **question-surface**: Compare the Task Board site as a dict
  ([#297](https://github.com/liatrio-labs/claude-code-gauntlet/pull/297),
  [`1f72159`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1f72159fe5236f53d897c6081bf1486cf0b0d2a8))

- **question-surface**: Pin the task-board gate boundary and the block's position
  ([#297](https://github.com/liatrio-labs/claude-code-gauntlet/pull/297),
  [`1f72159`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1f72159fe5236f53d897c6081bf1486cf0b0d2a8))


## v3.29.2 (2026-09-06)

### Bug Fixes

- **ci**: Address review findings on the Biome runner, boundary guard, and instruction files
  ([#295](https://github.com/liatrio-labs/claude-code-gauntlet/pull/295),
  [`1311d98`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1311d982a223a1235373104d4432fafe39c86aa9))

### Continuous Integration

- **js-lint**: Run the Biome gate from one pin file locally and in CI (#158, #176)
  ([#295](https://github.com/liatrio-labs/claude-code-gauntlet/pull/295),
  [`1311d98`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1311d982a223a1235373104d4432fafe39c86aa9))

### Testing

- **ci**: Cover cache refresh, retry-all-errors, the urllib and subprocess adapters, and the
  boundary predicate ([#295](https://github.com/liatrio-labs/claude-code-gauntlet/pull/295),
  [`1311d98`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1311d982a223a1235373104d4432fafe39c86aa9))

- **ci**: Pin the forbidden-basename tuple to a literal before deriving fixtures
  ([#295](https://github.com/liatrio-labs/claude-code-gauntlet/pull/295),
  [`1311d98`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1311d982a223a1235373104d4432fafe39c86aa9))

- **ci**: Pin the release URL, the exact vendored exemption, every forbidden basename, both
  CONTRIBUTING blocks, and cache precedence
  ([#295](https://github.com/liatrio-labs/claude-code-gauntlet/pull/295),
  [`1311d98`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1311d982a223a1235373104d4432fafe39c86aa9))


## v3.29.1 (2026-09-06)

### Bug Fixes

- **bench**: Add the G6 artifact-completeness gate and archive prior attempts (#165, #164, #173)
  ([#294](https://github.com/liatrio-labs/claude-code-gauntlet/pull/294),
  [`084b7b5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/084b7b5169534f4d7967ea6578557932d88365c3))

- **bench**: Report invalid UTF-8 as a G6 parse failure and grade completeness in one pass
  ([#294](https://github.com/liatrio-labs/claude-code-gauntlet/pull/294),
  [`084b7b5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/084b7b5169534f4d7967ea6578557932d88365c3))

### Documentation

- **bench**: Say --resume archives prior attempts too, in MEASUREMENT.md and the wf-record archiver
  docstring ([#294](https://github.com/liatrio-labs/claude-code-gauntlet/pull/294),
  [`084b7b5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/084b7b5169534f4d7967ea6578557932d88365c3))

### Testing

- **bench**: Archive a receipt-bearing report in the G4 regression; ratchet the bench floor to 87.7
  (CI #294: 88.66) ([#294](https://github.com/liatrio-labs/claude-code-gauntlet/pull/294),
  [`084b7b5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/084b7b5169534f4d7967ea6578557932d88365c3))

- **bench**: Pin the archiver's non-recursive and regular-file boundaries
  ([#294](https://github.com/liatrio-labs/claude-code-gauntlet/pull/294),
  [`084b7b5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/084b7b5169534f4d7967ea6578557932d88365c3))


## v3.29.0 (2026-09-05)

### Bug Fixes

- **filter**: Address PR #288 review comments after the main rebase
  ([#288](https://github.com/liatrio-labs/claude-code-gauntlet/pull/288),
  [`df2170d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/df2170dba500c243082ae23d0dd3b4d762b0f28e))

- **filter**: Review round 1 for REVIEW.md subtree scoping
  ([#288](https://github.com/liatrio-labs/claude-code-gauntlet/pull/288),
  [`df2170d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/df2170dba500c243082ae23d0dd3b4d762b0f28e))

- **filter**: Review round 2 for REVIEW.md subtree scoping
  ([#288](https://github.com/liatrio-labs/claude-code-gauntlet/pull/288),
  [`df2170d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/df2170dba500c243082ae23d0dd3b4d762b0f28e))

### Chores

- **ci**: Ratchet scripts and JS-branches coverage floors from the #288 CI measurement
  ([#288](https://github.com/liatrio-labs/claude-code-gauntlet/pull/288),
  [`df2170d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/df2170dba500c243082ae23d0dd3b4d762b0f28e))

### Features

- **filter**: Scope REVIEW.md thresholds and ignores per subtree
  ([#288](https://github.com/liatrio-labs/claude-code-gauntlet/pull/288),
  [`df2170d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/df2170dba500c243082ae23d0dd3b4d762b0f28e))

- **filter**: Scope REVIEW.md thresholds and ignores per subtree (#196)
  ([#288](https://github.com/liatrio-labs/claude-code-gauntlet/pull/288),
  [`df2170d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/df2170dba500c243082ae23d0dd3b4d762b0f28e))


## v3.28.2 (2026-09-05)

### Bug Fixes

- **build**: Keep pipeline.js under the Workflow tool's 512 KiB script cap
  ([#293](https://github.com/liatrio-labs/claude-code-gauntlet/pull/293),
  [`928587a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/928587aa15d7211625e1829ce1756e71b481d3bc))

- **build**: Keep pipeline.js under the Workflow tool's 512 KiB script cap (#292)
  ([#293](https://github.com/liatrio-labs/claude-code-gauntlet/pull/293),
  [`928587a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/928587aa15d7211625e1829ce1756e71b481d3bc))

### Testing

- **build**: Pin the strip, size-gate and terminator guards under review mutants
  ([#293](https://github.com/liatrio-labs/claude-code-gauntlet/pull/293),
  [`928587a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/928587aa15d7211625e1829ce1756e71b481d3bc))


## v3.28.1 (2026-09-05)

### Bug Fixes

- **verify**: Address the code-gauntlet review on PR #287
  ([#287](https://github.com/liatrio-labs/claude-code-gauntlet/pull/287),
  [`c07dc2b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c07dc2b2d43d6c71957e4f6c12d259ff2eb47460))

- **verify**: Exact slice-length accounting in planVerifySlices
  ([#287](https://github.com/liatrio-labs/claude-code-gauntlet/pull/287),
  [`c07dc2b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c07dc2b2d43d6c71957e4f6c12d259ff2eb47460))

- **verify**: Hand the slice-input to the executor inline, off the artifact-writer
  ([#287](https://github.com/liatrio-labs/claude-code-gauntlet/pull/287),
  [`c07dc2b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c07dc2b2d43d6c71957e4f6c12d259ff2eb47460))

- **verify**: Hand the slice-input to the executor inline, off the artifact-writer (#275)
  ([#287](https://github.com/liatrio-labs/claude-code-gauntlet/pull/287),
  [`c07dc2b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c07dc2b2d43d6c71957e4f6c12d259ff2eb47460))

- **verify**: Round-1 review fixes for the inline slice channel
  ([#287](https://github.com/liatrio-labs/claude-code-gauntlet/pull/287),
  [`c07dc2b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c07dc2b2d43d6c71957e4f6c12d259ff2eb47460))

- **verify**: Round-2 review fixes and the 50k inline budget
  ([#287](https://github.com/liatrio-labs/claude-code-gauntlet/pull/287),
  [`c07dc2b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c07dc2b2d43d6c71957e4f6c12d259ff2eb47460))

### Chores

- **verify**: Drop an unused local flagged by Biome
  ([#287](https://github.com/liatrio-labs/claude-code-gauntlet/pull/287),
  [`c07dc2b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c07dc2b2d43d6c71957e4f6c12d259ff2eb47460))


## v3.28.0 (2026-09-04)

### Bug Fixes

- **report**: Code-derived review-scope fallback, focused waist tests, registry-order docs
  ([#286](https://github.com/liatrio-labs/claude-code-gauntlet/pull/286),
  [`f6b1f85`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f6b1f85af98bdcd48edb9f4a67d8e2c5d0c0e3b6))

- **report**: Detector error outranks every scope fallback rule; receipt renders unknown for missing
  inputs ([#286](https://github.com/liatrio-labs/claude-code-gauntlet/pull/286),
  [`f6b1f85`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f6b1f85af98bdcd48edb9f4a67d8e2c5d0c0e3b6))

- **review**: Identity scan reads only the code-rendered report; script paths must equal the trusted
  basenames under pluginRoot; per-stage models row tested per provider
  ([#286](https://github.com/liatrio-labs/claude-code-gauntlet/pull/286),
  [`f6b1f85`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f6b1f85af98bdcd48edb9f4a67d8e2c5d0c0e3b6))

### Chores

- **ci**: Object.hasOwn for Biome; ratchet JS branches floor 88.6 -> 89.3 from PR CI 90.30
  ([#286](https://github.com/liatrio-labs/claude-code-gauntlet/pull/286),
  [`f6b1f85`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f6b1f85af98bdcd48edb9f4a67d8e2c5d0c0e3b6))

### Features

- **report**: Code-rendered Review Methodology and identity receipt
  ([#286](https://github.com/liatrio-labs/claude-code-gauntlet/pull/286),
  [`f6b1f85`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f6b1f85af98bdcd48edb9f4a67d8e2c5d0c0e3b6))

- **report**: Code-rendered Review Methodology and identity receipt (#182)
  ([#286](https://github.com/liatrio-labs/claude-code-gauntlet/pull/286),
  [`f6b1f85`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f6b1f85af98bdcd48edb9f4a67d8e2c5d0c0e3b6))

### Testing

- **report**: Pin the scope fallback table as disjoint fact rules behind the error rule
  ([#286](https://github.com/liatrio-labs/claude-code-gauntlet/pull/286),
  [`f6b1f85`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f6b1f85af98bdcd48edb9f4a67d8e2c5d0c0e3b6))


## v3.27.0 (2026-09-04)

### Bug Fixes

- **review**: Address the code-gauntlet LOWs on #285
  ([#285](https://github.com/liatrio-labs/claude-code-gauntlet/pull/285),
  [`58d5c2c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/58d5c2c2759ce598924c6fea04edf6cd7b2a2577))

### Chores

- **bench**: Ledger row for mini-20260903-204424-e8b3af7
  ([#284](https://github.com/liatrio-labs/claude-code-gauntlet/pull/284),
  [`9874b9e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9874b9eeb89b5dba0464aa353b0c3118b7d4f086))

- **ci**: Ratchet coverage floors from the #285 CI measurement (Python 93.7, JS branches 88.6)
  ([#285](https://github.com/liatrio-labs/claude-code-gauntlet/pull/285),
  [`58d5c2c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/58d5c2c2759ce598924c6fea04edf6cd7b2a2577))

### Documentation

- **agents**: Compress the coverage-floor history to stay inside the AGENTS.md budget
  ([#285](https://github.com/liatrio-labs/claude-code-gauntlet/pull/285),
  [`58d5c2c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/58d5c2c2759ce598924c6fea04edf6cd7b2a2577))

- **apply_validations**: Describe the optional reachability field in the bridge docstrings
  ([#285](https://github.com/liatrio-labs/claude-code-gauntlet/pull/285),
  [`58d5c2c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/58d5c2c2759ce598924c6fea04edf6cd7b2a2577))

- **readme**: Point the latest-measurement paragraph at the 2026-09-03 mini
  ([#284](https://github.com/liatrio-labs/claude-code-gauntlet/pull/284),
  [`9874b9e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9874b9eeb89b5dba0464aa353b0c3118b7d4f086))

### Features

- **validate**: Structured reachability replaces the validator 65 cap (#115)
  ([#285](https://github.com/liatrio-labs/claude-code-gauntlet/pull/285),
  [`58d5c2c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/58d5c2c2759ce598924c6fea04edf6cd7b2a2577))

- **validate**: Structured reachability replaces the validator's 65 cap
  ([#285](https://github.com/liatrio-labs/claude-code-gauntlet/pull/285),
  [`58d5c2c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/58d5c2c2759ce598924c6fea04edf6cd7b2a2577))


## v3.26.0 (2026-09-03)

### Bug Fixes

- **rules**: Realpath-only marker, verbatim text, normalised changed entries, failure receipt
  sources ([#283](https://github.com/liatrio-labs/claude-code-gauntlet/pull/283),
  [`e8b3af7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e8b3af723456d0626e1387d254dcd796fdc8a629))

### Chores

- **ci**: Ratchet coverage floors from the #283 CI measurement
  ([#283](https://github.com/liatrio-labs/claude-code-gauntlet/pull/283),
  [`e8b3af7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e8b3af723456d0626e1387d254dcd796fdc8a629))

### Features

- **rules**: Code-emitted provenance wrapper on project-rules sources
  ([#283](https://github.com/liatrio-labs/claude-code-gauntlet/pull/283),
  [`e8b3af7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e8b3af723456d0626e1387d254dcd796fdc8a629))

- **rules**: Code-emitted provenance wrapper on project-rules sources (#82)
  ([#283](https://github.com/liatrio-labs/claude-code-gauntlet/pull/283),
  [`e8b3af7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e8b3af723456d0626e1387d254dcd796fdc8a629))

### Refactoring

- **rules**: Drop dead normpath in changed-entry normalisation
  ([#283](https://github.com/liatrio-labs/claude-code-gauntlet/pull/283),
  [`e8b3af7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e8b3af723456d0626e1387d254dcd796fdc8a629))

- **rules**: Single receipt-source projection, clearer normalise docstring
  ([#283](https://github.com/liatrio-labs/claude-code-gauntlet/pull/283),
  [`e8b3af7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e8b3af723456d0626e1387d254dcd796fdc8a629))


## v3.25.0 (2026-09-03)

### Bug Fixes

- **checkpoints**: Refuse schema-malformed replayed findings at the shape gate; pin the footer-label
  ban and the position-less trailer
  ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

- **report**: Always render on replay; one exclusion mechanism; unknown-severity counts
  ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

- **report**: Total renderer over malformed replayed findings; one severity order for headings and
  counts ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

- **review**: Address the PR #276 gauntlet findings (doc typo, three renderer test gaps, placeholder
  issue ref) ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

### Chores

- **ci**: Ratchet scripts and JS-branches floors from the #276 CI measurement; explicit
  concatenation in identity bodies
  ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

### Documentation

- **bench**: Record the v3.24 post-#273 paired mini; ignore uv.lock
  ([#274](https://github.com/liatrio-labs/claude-code-gauntlet/pull/274),
  [`672a512`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/672a51238d0e86a78be7cbc3b17b407cca0ef658))

### Features

- **conventions**: Chat emoji convention, headless line-anchor guard, adjacent retargets
  ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

- **delivery**: Brand the inline comment trailer and the summary comment header
  ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

- **identity**: One canonical source for the brand mark and severity emoji
  ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

- **report**: Render the report in code, brand every delivered surface (#36, #67, #181)
  ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

- **report**: Render the report in code; delete the report-writer agent (#36, #67, #181)
  ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

### Testing

- **delivery**: Harden the S2 review-round-2 pins; generate the inline-comment doc samples
  ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

- **guards**: Exact STAGE_DEFAULTS table pin; instruction-layout guard fails loudly on a missing
  tracked file ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))

- **layout**: Raise the AGENTS.md size ratchet for the #276 floor-history sentence
  ([#276](https://github.com/liatrio-labs/claude-code-gauntlet/pull/276),
  [`d617c56`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d617c568dc52ba3a43d1985e8e152e7473de37b2))


## v3.24.0 (2026-09-01)

### Chores

- **deps**: Bump github/codeql-action/upload-sarif in the actions group
  ([#263](https://github.com/liatrio-labs/claude-code-gauntlet/pull/263),
  [`dac6634`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/dac6634d43bb0fc8050f0d4e3ca3a77f52f4633c))

### Features

- **filter**: Pattern registry + config/homoglyph/whitespace/confusables twin convergence
  (#241-#244, #272) ([#273](https://github.com/liatrio-labs/claude-code-gauntlet/pull/273),
  [`2cb9104`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2cb91045f4b6839c84d2623155fe9ad32035c159))


## v3.23.3 (2026-08-31)

### Bug Fixes

- **pipeline**: Disclose the no-op resume a fed-back compact or truncated return produces
  ([#271](https://github.com/liatrio-labs/claude-code-gauntlet/pull/271),
  [`4663ab4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4663ab427b655bc148e6674b75dc40886f4b0d03))

- **pipeline**: Disclose the no-op resume a fed-back compact or truncated return produces (#270)
  ([#271](https://github.com/liatrio-labs/claude-code-gauntlet/pull/271),
  [`4663ab4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4663ab427b655bc148e6674b75dc40886f4b0d03))

### Chores

- **ci**: Ratchet the JS lines/branches floors to 98.2/87.3
  ([#271](https://github.com/liatrio-labs/claude-code-gauntlet/pull/271),
  [`4663ab4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4663ab427b655bc148e6674b75dc40886f4b0d03))

### Testing

- **pipeline**: Pin the non-array completed sub-case of the discard gap (PR #271 review)
  ([#271](https://github.com/liatrio-labs/claude-code-gauntlet/pull/271),
  [`4663ab4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4663ab427b655bc148e6674b75dc40886f4b0d03))


## v3.23.2 (2026-08-31)

### Bug Fixes

- **filter**: Coerce the remaining confidence/severity read sites, honor the 1.0pp floor policy (PR
  #269 review) ([#269](https://github.com/liatrio-labs/claude-code-gauntlet/pull/269),
  [`ef2401a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ef2401a0ef88a408f1640aa26b1a5a864dfbe8dc))

- **filter,pipeline**: Type-coerce scanned finding fields, count exclusion eliminations, disclose
  the discarded resume (#266, #267, #268)
  ([#269](https://github.com/liatrio-labs/claude-code-gauntlet/pull/269),
  [`ef2401a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ef2401a0ef88a408f1640aa26b1a5a864dfbe8dc))

### Chores

- **ci**: Raise the AGENTS.md set budget for the floors-history line
  ([#269](https://github.com/liatrio-labs/claude-code-gauntlet/pull/269),
  [`ef2401a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ef2401a0ef88a408f1640aa26b1a5a864dfbe8dc))

- **ci**: Ratchet the JS branches coverage floor to 86.9
  ([#269](https://github.com/liatrio-labs/claude-code-gauntlet/pull/269),
  [`ef2401a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ef2401a0ef88a408f1640aa26b1a5a864dfbe8dc))


## v3.23.1 (2026-08-31)

### Bug Fixes

- **pipeline**: Derive the strict-row test loop from the exported shape table
  ([#264](https://github.com/liatrio-labs/claude-code-gauntlet/pull/264),
  [`2662a6c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2662a6c3908dc49ac7c51b0a05849a92897239f5))

- **pipeline,filter**: Shape-gate replayed checkpoints pre-dispatch, pin the citation-scan decline
  (#248, #250, #247) ([#264](https://github.com/liatrio-labs/claude-code-gauntlet/pull/264),
  [`2662a6c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2662a6c3908dc49ac7c51b0a05849a92897239f5))


## v3.23.0 (2026-08-28)

### Bug Fixes

- **filter**: Placeholder-title set keys on stub vocabulary, drop bare-word entries
  ([#257](https://github.com/liatrio-labs/claude-code-gauntlet/pull/257),
  [`75262d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/75262d309fec481d1035ff71fc9c0913ba4becb9))

- **filter**: Scheme-general url directives, attribute-tolerant markers, placeholder-gated INSERT,
  separator respells ([#257](https://github.com/liatrio-labs/claude-code-gauntlet/pull/257),
  [`75262d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/75262d309fec481d1035ff71fc9c0913ba4becb9))

### Documentation

- **skill**: Align injection-artifact field framing with combined-scan
  ([#257](https://github.com/liatrio-labs/claude-code-gauntlet/pull/257),
  [`75262d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/75262d309fec481d1035ff71fc9c0913ba4becb9))

### Features

- **filter,pipeline**: Combined-scan unification, pattern-shape fixes, replay filtering belt (#256,
  #254, #253) ([#257](https://github.com/liatrio-labs/claude-code-gauntlet/pull/257),
  [`75262d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/75262d309fec481d1035ff71fc9c0913ba4becb9))

- **pipeline**: Replay-time injection filtering belt for challenge checkpoints
  ([#257](https://github.com/liatrio-labs/claude-code-gauntlet/pull/257),
  [`75262d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/75262d309fec481d1035ff71fc9c0913ba4becb9))

### Refactoring

- **filter**: Unify all injection content sets to combined-scan, retire the title pass
  ([#257](https://github.com/liatrio-labs/claude-code-gauntlet/pull/257),
  [`75262d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/75262d309fec481d1035ff71fc9c0913ba4becb9))

### Testing

- **filter**: Close isolating-test gap on two #254 separator respells
  ([#257](https://github.com/liatrio-labs/claude-code-gauntlet/pull/257),
  [`75262d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/75262d309fec481d1035ff71fc9c0913ba4becb9))

- **filter**: Pin the SQL privilege-list kept carve-out for the noun-gated INSERT marker (gauntlet
  review) ([#257](https://github.com/liatrio-labs/claude-code-gauntlet/pull/257),
  [`75262d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/75262d309fec481d1035ff71fc9c0913ba4becb9))


## v3.22.1 (2026-08-27)

### Bug Fixes

- **filter**: Directive-gate base64/hex/auto-approve injection patterns, drop un-narrowable
  url/navigate shapes, empty the title-scan exclusion list
  ([#252](https://github.com/liatrio-labs/claude-code-gauntlet/pull/252),
  [`bcc3917`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/bcc39172c49764bb0f93dd22df5f30499779ca1f))


## v3.22.0 (2026-08-27)

### Chores

- **ci**: Ratchet JS coverage floors to 86.5 branches / 97.6 functions
  ([#251](https://github.com/liatrio-labs/claude-code-gauntlet/pull/251),
  [`d748e10`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d748e1066717616b42f6bb6024e7476989955ff3))

### Features

- **filter**: Title scan for the six content sets minus four measured-noisy patterns
  ([#251](https://github.com/liatrio-labs/claude-code-gauntlet/pull/251),
  [`d748e10`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d748e1066717616b42f6bb6024e7476989955ff3))

- **filter**: Title scan for the six content sets minus four measured-noisy patterns (#215)
  ([#251](https://github.com/liatrio-labs/claude-code-gauntlet/pull/251),
  [`d748e10`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d748e1066717616b42f6bb6024e7476989955ff3))


## v3.21.0 (2026-08-26)

### Bug Fixes

- **pipeline**: Also strip the persisted findings the derived path projects from
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **pipeline**: Preserve the tolerated malformed-checkpoint envelope, extend belt to eliminated
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **pipeline**: Re-apply the prose-field strip when challenge is replayed from a checkpoint
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **pipeline**: Tolerate malformed checkpoint lists in the replay belt
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

### Chores

- Re-trigger CI after dropped workflow events
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- Remove accidentally committed uv.lock
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **ci**: Ratchet JS coverage floors from the #249 CI measurement
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

### Documentation

- **code-gauntlet**: Update the filter-stage doc for the generalized citation-field strip
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **test**: Pin the boundary-parity seed strings as injection-pattern-free
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

### Features

- **filter**: Mirror the citation-field strip in the JS twin
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **filter**: Scan claude_md_rule/spec_text with the injection sets, strip on match
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **filter**: Scan claude_md_rule/spec_text with the injection sets, strip on match (#213)
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

### Testing

- **filter**: Drop the splice substring guard, the emission test is the structural proof
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **filter**: Mutation guards, spliced stats emission, direct belt-function coverage
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **filter**: Upgrade the stats lockstep guard to a real emission assertion
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **parity**: Fix the spec_text_scan vuln-intro row to actually match its pattern
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))

- **parity**: Generalize the removal-reason tolerance to every scanned prose field
  ([#249](https://github.com/liatrio-labs/claude-code-gauntlet/pull/249),
  [`0b5f720`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0b5f720fd28e40519e673f54001ef5ccb5d57746))


## v3.20.1 (2026-08-26)

### Bug Fixes

- **ci**: Pin GitPython 3.1.59 in the release job (#245)
  ([#246](https://github.com/liatrio-labs/claude-code-gauntlet/pull/246),
  [`7137647`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/71376470acce1f31032ea62375c538eca88ebd4d))

- **filter**: Pin the filter twins' unicode word-boundary/whitespace/fold semantics (#211, folds
  #214) ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))

- **filter**: Pin the filter-twin unicode word-boundary/whitespace/fold class
  ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))

- **filter**: Round-1 adjudication fixes for #211 (countWords, guard gaps, docs)
  ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))

- **filter**: Round-2 adjudication fixes for #211 (byte-identity scanner, register accuracy)
  ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))

- **scripts**: Span the first-run anchor across n-field sentences; cite the CI coverage measurement
  ([#239](https://github.com/liatrio-labs/claude-code-gauntlet/pull/239),
  [`f6458d9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f6458d9bf022ad56b0117301421f3dbdd5fd4562))

- **tests**: Apply PR #240 gauntlet-review lows (in-memory check(), fixture-path comment)
  ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))

- **tests**: Non-corrupting check mode for record_parity.py (folds #214)
  ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))

### Code Style

- Pre-commit fixes (ruff format/check) for the #211 changes
  ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))

### Documentation

- **register**: File the three #211 residuals on the filter-twins row
  ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))

### Refactoring

- **agents**: Generate dispatch-requirement contract sentences from the registry
  ([#239](https://github.com/liatrio-labs/claude-code-gauntlet/pull/239),
  [`f6458d9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f6458d9bf022ad56b0117301421f3dbdd5fd4562))

- **agents**: Generate dispatch-requirement contract sentences from the registry (#238)
  ([#239](https://github.com/liatrio-labs/claude-code-gauntlet/pull/239),
  [`f6458d9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f6458d9bf022ad56b0117301421f3dbdd5fd4562))

### Testing

- **filter**: Structural guard + unit/membership pins for the #211 unicode class
  ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))

- **parity**: NEL word-count fixture -- close a mutation-testing gap
  ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))

- **parity**: Red-first fixtures for the filter-twin unicode divergence
  ([#240](https://github.com/liatrio-labs/claude-code-gauntlet/pull/240),
  [`727a26c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/727a26c1d8e8cb2fba5e27b76135a2e5981e1099))


## v3.20.0 (2026-08-25)

### Bug Fixes

- **review**: Apply the two gauntlet LOWs — comment row-count and isPlainObject reuse
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))

- **schema**: Apply delta-round-3 corrections to the #218 conditional-required construct
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))

- **tests**: Narrow re.Match for pyright in the delivery-guide bash-example test
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))

- **tests**: The OMIT half of the requiredWhenDimension contract guard was never asserted
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))

### Documentation

- **agents**: Document requiredWhenDimension and the conditional dispatch phrase
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))

- **machine-parsed-strings**: Correct the stale exclusion-hack note on the dispatch-required row
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))

- **policy**: Document policy.gateway in the waist-shape docs orchestrators actually copy
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))

### Features

- **schema**: Dimension-conditional dispatch requirement gated to first-party-direct runs (#218)
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))

- **schema**: Gate a conditional per-dimension required construct behind conditionalSchemaActive
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))

### Testing

- **dimensions**: Lockstep pytest coverage for requiredWhenDimension
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))

- **workflows**: Cover the conditional per-dimension schema gate
  ([#237](https://github.com/liatrio-labs/claude-code-gauntlet/pull/237),
  [`5703094`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/57030949e6367fb43f787d35afbc31544ff1def7))


## v3.19.0 (2026-08-25)

### Bug Fixes

- **post-review**: Address PR #236 review comments
  ([#236](https://github.com/liatrio-labs/claude-code-gauntlet/pull/236),
  [`21367d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21367d3053743dbc28c45e0e4a4b5a2612ac45ed))

### Chores

- **ci**: Ratchet the scripts coverage floor to 92.7 from the #236 CI measurement
  ([#236](https://github.com/liatrio-labs/claude-code-gauntlet/pull/236),
  [`21367d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21367d3053743dbc28c45e0e4a4b5a2612ac45ed))

### Documentation

- **delivery**: State the overlap-fence demotion rule, reverse the prior ratification
  ([#236](https://github.com/liatrio-labs/claude-code-gauntlet/pull/236),
  [`21367d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21367d3053743dbc28c45e0e4a4b5a2612ac45ed))

### Features

- **delivery**: Demote a fence that overlaps an already-kept fence in the same file
  ([#236](https://github.com/liatrio-labs/claude-code-gauntlet/pull/236),
  [`21367d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21367d3053743dbc28c45e0e4a4b5a2612ac45ed))

- **delivery**: Overlap-aware suggestion fence demotion (#223, folds #224)
  ([#236](https://github.com/liatrio-labs/claude-code-gauntlet/pull/236),
  [`21367d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21367d3053743dbc28c45e0e4a4b5a2612ac45ed))

### Testing

- **bench**: Cover skipped-section prose and fenced bodies in the real-poster equality guard
  ([#235](https://github.com/liatrio-labs/claude-code-gauntlet/pull/235),
  [`4c43ab2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4c43ab2d251edf1c94235472f3856e8eb2160ba5))

- **bench**: Drive post_gitlab's no-line skip branch through the fenced equality case
  ([#235](https://github.com/liatrio-labs/claude-code-gauntlet/pull/235),
  [`4c43ab2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4c43ab2d251edf1c94235472f3856e8eb2160ba5))

- **bench**: Make the wrapped skipped-list literals explicit concatenations
  ([#235](https://github.com/liatrio-labs/claude-code-gauntlet/pull/235),
  [`4c43ab2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4c43ab2d251edf1c94235472f3856e8eb2160ba5))

- **bench**: Mirror the overlap-demotion decision through the real posters
  ([#236](https://github.com/liatrio-labs/claude-code-gauntlet/pull/236),
  [`21367d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21367d3053743dbc28c45e0e4a4b5a2612ac45ed))

- **delivery**: Pin the overlap-demotion index basis and partial-delivery threading
  ([#236](https://github.com/liatrio-labs/claude-code-gauntlet/pull/236),
  [`21367d3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/21367d3053743dbc28c45e0e4a4b5a2612ac45ed))


## v3.18.2 (2026-08-24)

### Bug Fixes

- **bench**: Resolve payload-mirror comment paths through diff_path_spelling (#232)
  ([#233](https://github.com/liatrio-labs/claude-code-gauntlet/pull/233),
  [`d3bc427`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d3bc427f8f3329c8612bbec29038a29b4d388e55))


## v3.18.1 (2026-08-24)

### Bug Fixes

- **delivery**: Fail the suggestion fence closed on a same-diff a/-b/ path collision
  ([#231](https://github.com/liatrio-labs/claude-code-gauntlet/pull/231),
  [`7061a60`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7061a6007868095522704eb7e9d00aa0441d434f))

- **delivery**: Fail the suggestion fence closed on a same-diff a/-b/ path collision (#229)
  ([#231](https://github.com/liatrio-labs/claude-code-gauntlet/pull/231),
  [`7061a60`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7061a6007868095522704eb7e9d00aa0441d434f))

### Chores

- **ci**: Ratchet scripts coverage floor to 92.6 from the #231 CI measurement
  ([#231](https://github.com/liatrio-labs/claude-code-gauntlet/pull/231),
  [`7061a60`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7061a6007868095522704eb7e9d00aa0441d434f))

- **deps**: Bump github/codeql-action/upload-sarif in the actions group
  ([#230](https://github.com/liatrio-labs/claude-code-gauntlet/pull/230),
  [`d75ef86`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d75ef868990eb98fb79344106c45299350a44846))


## v3.18.0 (2026-08-20)

### Features

- **report**: Render apply-checked suggested_fix_code patches into a sibling artifact
  ([#228](https://github.com/liatrio-labs/claude-code-gauntlet/pull/228),
  [`422d101`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/422d1018bee6a26d6337c005d9b69792098f9d8f))

- **report**: Render apply-checked suggested_fix_code patches into a sibling artifact (#226)
  ([#228](https://github.com/liatrio-labs/claude-code-gauntlet/pull/228),
  [`422d101`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/422d1018bee6a26d6337c005d9b69792098f9d8f))

### Refactoring

- **report**: Fold the pre-oracle receipt into one helper; fix stale dropSuggestedFixCode comment;
  pin the stamps-only strip shape (#226 review)
  ([#228](https://github.com/liatrio-labs/claude-code-gauntlet/pull/228),
  [`422d101`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/422d1018bee6a26d6337c005d9b69792098f9d8f))


## v3.17.1 (2026-08-20)

### Bug Fixes

- **delivery**: Migrate post_review parse_diff_lines onto diff_lines.walk_diff (#163)
  ([#227](https://github.com/liatrio-labs/claude-code-gauntlet/pull/227),
  [`5b4829c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5b4829c04abf9422e1b84de621233b87fe6b75b2))

### Refactoring

- **scripts**: Migrate post_review parse_diff_lines onto diff_lines.walk_diff
  ([#227](https://github.com/liatrio-labs/claude-code-gauntlet/pull/227),
  [`5b4829c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5b4829c04abf9422e1b84de621233b87fe6b75b2))

### Testing

- **docs**: Make _TENS the single source for every tens word (#163 review)
  ([#227](https://github.com/liatrio-labs/claude-code-gauntlet/pull/227),
  [`5b4829c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5b4829c04abf9422e1b84de621233b87fe6b75b2))


## v3.17.0 (2026-08-20)

### Features

- **report**: Strip suggested_fix_code from every report-path model input
  ([#225](https://github.com/liatrio-labs/claude-code-gauntlet/pull/225),
  [`93b8631`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/93b8631d8cb2e6010980bbec6fa9ce441b0b4e45))


## v3.16.0 (2026-08-20)

### Features

- **delivery**: Emit GitLab suggestion:-m+n so multi-line patches ship instead of downgrading
  ([#222](https://github.com/liatrio-labs/claude-code-gauntlet/pull/222),
  [`6865bc6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6865bc6068d54e663c3313f330bd9a9b4afcdf01))


## v3.15.0 (2026-08-19)

### Features

- **delivery**: Suggested_fix_code end-to-end, gated on a deterministic apply-check
  ([#221](https://github.com/liatrio-labs/claude-code-gauntlet/pull/221),
  [`67b4cc9`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/67b4cc927885d38f271953b181ad4ceb30fd475a))


## v3.14.0 (2026-08-19)

### Bug Fixes

- **tests**: Address PR #217 review comments on the OMIT parser
  ([#217](https://github.com/liatrio-labs/claude-code-gauntlet/pull/217),
  [`78f68bb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/78f68bbcf8faa981f62d217c54e8b12f63320fef))

- **tests**: Remove exponential backtracking from the array-value OMIT parser
  ([#217](https://github.com/liatrio-labs/claude-code-gauntlet/pull/217),
  [`78f68bb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/78f68bbcf8faa981f62d217c54e8b12f63320fef))

### Features

- **workflows**: Per-dimension required mechanism in the finding schema
  ([#217](https://github.com/liatrio-labs/claude-code-gauntlet/pull/217),
  [`78f68bb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/78f68bbcf8faa981f62d217c54e8b12f63320fef))


## v3.13.0 (2026-08-18)

### Bug Fixes

- **style**: Omit undefined empty matcher in SessionStart hook
  ([#216](https://github.com/liatrio-labs/claude-code-gauntlet/pull/216),
  [`ec19b3a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ec19b3aaef4d30e1ac4ff4e15b572d7f7264312f))

- **style**: Review fixes for output-discipline mechanism
  ([#216](https://github.com/liatrio-labs/claude-code-gauntlet/pull/216),
  [`ec19b3a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ec19b3aaef4d30e1ac4ff4e15b572d7f7264312f))

- **style**: Second-round review fixes
  ([#216](https://github.com/liatrio-labs/claude-code-gauntlet/pull/216),
  [`ec19b3a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ec19b3aaef4d30e1ac4ff4e15b572d7f7264312f))

### Features

- **style**: Check in SessionStart hook activation
  ([#216](https://github.com/liatrio-labs/claude-code-gauntlet/pull/216),
  [`ec19b3a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ec19b3aaef4d30e1ac4ff4e15b572d7f7264312f))

- **style**: Output-discipline rule sources, generator, and session carrier
  ([#216](https://github.com/liatrio-labs/claude-code-gauntlet/pull/216),
  [`ec19b3a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ec19b3aaef4d30e1ac4ff4e15b572d7f7264312f))

- **style**: Output-discipline rules, generator, and SessionStart carrier
  ([#216](https://github.com/liatrio-labs/claude-code-gauntlet/pull/216),
  [`ec19b3a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ec19b3aaef4d30e1ac4ff4e15b572d7f7264312f))


## v3.12.2 (2026-08-18)

### Bug Fixes

- **filter**: Deterministic content gates for the suggestion field (#62)
  ([#210](https://github.com/liatrio-labs/claude-code-gauntlet/pull/210),
  [`c5b4d6b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c5b4d6b7cee97ac24fdef9e7f849cc8d7187cb76))

### Documentation

- **bench**: Record v3.12 paired mini-subset A result; consolidation wording
  ([#209](https://github.com/liatrio-labs/claude-code-gauntlet/pull/209),
  [`67cf5b1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/67cf5b1cf02781eb357d960f869b0b32886cf9b5))


## v3.12.1 (2026-08-18)

### Bug Fixes

- **post-review**: Recognize legacy group bodies to avoid duplicating corroborator content on rerun
  ([#208](https://github.com/liatrio-labs/claude-code-gauntlet/pull/208),
  [`3b9e52a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3b9e52a465f46dec59042601e92e5478c76bb8d4))

- **post-review**: Unanchored corroborators participate in rerun dedup and delivery
  ([#208](https://github.com/liatrio-labs/claude-code-gauntlet/pull/208),
  [`3b9e52a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3b9e52a465f46dec59042601e92e5478c76bb8d4))


## v3.12.0 (2026-08-18)

### Bug Fixes

- **consolidation**: Clear stale consolidation stamps on re-run
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- **post-review**: Fan out corroborators when a group discussion is lost
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- **post-review**: GitLab loss counters count findings, not groups
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- **post-review**: Key GitLab dedup per group member, not per discussion
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- **report**: Document corroborations field and fix two-primary group drop
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

### Chores

- **deps**: Bump the actions group with 2 updates
  ([#203](https://github.com/liatrio-labs/claude-code-gauntlet/pull/203),
  [`26977ae`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/26977ae78c113f7333aae67c864e1073652eedc7))

- **workflows**: Update stale build.js concat-order comment for consolidateCrossAgent
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

### Code Style

- Apply ruff-format to touched test files
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

### Documentation

- Agent survives verify join; skipped section notes group-degraded members
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- Fix stale dedup wording and fixture path after consolidation rename
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- **apply-challenges**: Describe the re-run as consolidation, not dedup
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

### Features

- Consensus consolidation — boost-never-drop, agent-identity re-land, origin-aware ranking, payload
  consolidation (#22, #73, #84)
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- **post-review**: Consolidate delivery payload per group (#22 D2)
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- **scripts**: Python twins mirror consolidate_cross_agent + origin-aware ranking (#22 D1, D3)
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- **workflows**: Consolidate report findings list by group (#22 D2)
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- **workflows**: JS core -- consolidateCrossAgent + origin-aware consensus/ranking (#22 D1, D3)
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

### Refactoring

- **filter**: One definition of the proximity bucket formula
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

### Testing

- **parity**: Reshape golden fixtures for consolidate_cross_agent + origin-aware ranking (#22 D6)
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))

- **post-review**: Pin the line-is-None whole-group degrade fan-out
  ([#206](https://github.com/liatrio-labs/claude-code-gauntlet/pull/206),
  [`46c91e1`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/46c91e1adb8e003df87cced28215faac96c796ba))


## v3.11.4 (2026-08-17)

### Bug Fixes

- **workflows**: Bound implausible discovery-agent line spans at intake
  ([#205](https://github.com/liatrio-labs/claude-code-gauntlet/pull/205),
  [`65c4b3c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/65c4b3c5e79713575112e3afccf44321f88faf1e))

### Testing

- **workflows**: Pin the span-0 keep boundary; correct the maxLineSpan-0 comment
  ([#205](https://github.com/liatrio-labs/claude-code-gauntlet/pull/205),
  [`65c4b3c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/65c4b3c5e79713575112e3afccf44321f88faf1e))


## v3.11.3 (2026-08-17)

### Bug Fixes

- **post-review**: Close marker-forgery and footer-suppression gaps in skipped section
  ([#200](https://github.com/liatrio-labs/claude-code-gauntlet/pull/200),
  [`6f375c8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6f375c8cfa3c32269f5e644a970a6a4ae0023eb3))

- **post-review**: Degrade skipped findings into the review body
  ([#200](https://github.com/liatrio-labs/claude-code-gauntlet/pull/200),
  [`6f375c8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6f375c8cfa3c32269f5e644a970a6a4ae0023eb3))

- **post-review**: Degrade unanchorable findings into the review body (#192)
  ([#200](https://github.com/liatrio-labs/claude-code-gauntlet/pull/200),
  [`6f375c8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6f375c8cfa3c32269f5e644a970a6a4ae0023eb3))

- **post-review**: Guard GitHub no-line findings and multi-line ranges
  ([#200](https://github.com/liatrio-labs/claude-code-gauntlet/pull/200),
  [`6f375c8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6f375c8cfa3c32269f5e644a970a6a4ae0023eb3))

- **post-review**: Neutralize forgery across the whole skipped section
  ([#200](https://github.com/liatrio-labs/claude-code-gauntlet/pull/200),
  [`6f375c8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6f375c8cfa3c32269f5e644a970a6a4ae0023eb3))

### Chores

- Retrigger CI after GitHub 429 outage flakes
  ([#200](https://github.com/liatrio-labs/claude-code-gauntlet/pull/200),
  [`6f375c8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6f375c8cfa3c32269f5e644a970a6a4ae0023eb3))


## v3.11.2 (2026-08-17)

### Bug Fixes

- **skills**: Pin the Workflow availability check to passive self-inspection
  ([#202](https://github.com/liatrio-labs/claude-code-gauntlet/pull/202),
  [`72239e3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72239e332ea88163f8d55d0221e4e3aa5e1fd9ac))

- **skills**: Pin Workflow availability check to passive self-inspection (#201)
  ([#202](https://github.com/liatrio-labs/claude-code-gauntlet/pull/202),
  [`72239e3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72239e332ea88163f8d55d0221e4e3aa5e1fd9ac))

### Refactoring

- **skills**: Drop incident citations from the Workflow check — rule only
  ([#202](https://github.com/liatrio-labs/claude-code-gauntlet/pull/202),
  [`72239e3`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/72239e332ea88163f8d55d0221e4e3aa5e1fd9ac))


## v3.11.1 (2026-08-17)

### Bug Fixes

- **skills**: Address PR #199 review comments — gate posting on the delivery answer, registry
  analogy, offender aggregation
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **skills**: Apply adversarial review round 1 findings
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **skills**: Round 2 final items — restore headless-only Chat, fix scope wording
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **tests**: Guard against None from _HEADER.search in the fixture test
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

### Documentation

- **skills**: Fix a leftover Phase 1 delivery-method reference
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **skills**: Update headless index and hard rules for the two-question Phase 8 (#35, #153)
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

### Refactoring

- **skills**: Delete Phase 1 question templates and model-tier read (#35, #153)
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **skills**: Delete the dismissed-findings flow from delivery-guide.md
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **skills**: Retire Phase 1 pre-flight configuration gate
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **skills**: Rewrite Phase 8 to exactly two questions
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **skills**: Single-source REVIEW.md notices and drop Model Tier (#35, #153)
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **skills**: Stamp delivery.tier without a Phase 1 answer
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **skills**: Stop emitting Model Tier and modernize build-review-md questions (#153, #35)
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

- **skills**: Zero upfront questions — two-question Phase 8, state-based config gate (#35, #153)
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))

### Testing

- **question-surface**: Register Resolved config: and pin the question surface
  ([#199](https://github.com/liatrio-labs/claude-code-gauntlet/pull/199),
  [`0c6e372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0c6e372e709347b0706ce1991d8fa237e26477e1))


## v3.11.0 (2026-08-16)

### Bug Fixes

- **pipeline**: Stale scope-derivation comment, SKILL.md null-tolerance list, resumed-run scope test
  ([#195](https://github.com/liatrio-labs/claude-code-gauntlet/pull/195),
  [`c94fd7a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c94fd7a4f21569d4380efb31043a45ed37931cce))

### Documentation

- **code-gauntlet**: Retire the agentFlags derivation rule from SKILL.md/phase docs (#24 req 4)
  ([#195](https://github.com/liatrio-labs/claude-code-gauntlet/pull/195),
  [`c94fd7a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c94fd7a4f21569d4380efb31043a45ed37931cce))

### Features

- **args**: Derive agentFlags deterministically from riskTable/scopeAnswer (#24 req 1-5)
  ([#195](https://github.com/liatrio-labs/claude-code-gauntlet/pull/195),
  [`c94fd7a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c94fd7a4f21569d4380efb31043a45ed37931cce))

- **args**: Deterministic agentFlags derivation from riskTable/scopeAnswer (#24 sub-PR 3)
  ([#195](https://github.com/liatrio-labs/claude-code-gauntlet/pull/195),
  [`c94fd7a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c94fd7a4f21569d4380efb31043a45ed37931cce))


## v3.10.0 (2026-08-16)

### Bug Fixes

- **reviewMd**: Make precedence structural, provenance per-axis, merge scope honest (#24 PR2
  adversarial review) ([#197](https://github.com/liatrio-labs/claude-code-gauntlet/pull/197),
  [`34f24ec`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/34f24ec980cc07a039d59cf42fc426e62a047393))

### Features

- **args**: In-pipeline REVIEW.md parse via reviewMd/exclusionsText waist fields (#24 sub-PR 2)
  ([#197](https://github.com/liatrio-labs/claude-code-gauntlet/pull/197),
  [`34f24ec`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/34f24ec980cc07a039d59cf42fc426e62a047393))

- **args**: ReviewMd/exclusionsText waist fields + resolveReviewConfig merge (#24 req 2/4)
  ([#197](https://github.com/liatrio-labs/claude-code-gauntlet/pull/197),
  [`34f24ec`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/34f24ec980cc07a039d59cf42fc426e62a047393))

### Testing

- **stages**: Cover the 'preParsed' reviewConfigSource echo at runWith level (#24 req 2/4)
  ([#197](https://github.com/liatrio-labs/claude-code-gauntlet/pull/197),
  [`34f24ec`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/34f24ec980cc07a039d59cf42fc426e62a047393))


## v3.9.0 (2026-08-16)

### Bug Fixes

- **limits**: Apply adversarial-review fixes for the limits waist
  ([#193](https://github.com/liatrio-labs/claude-code-gauntlet/pull/193),
  [`4483326`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/448332685a6c04b6ec15189a22d5ea756671f313))

- **stages**: Interpolate VERIFY_ATTEMPTS_PER_SLICE value in the verify_fanout gap (PR #193 review)
  ([#193](https://github.com/liatrio-labs/claude-code-gauntlet/pull/193),
  [`4483326`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/448332685a6c04b6ec15189a22d5ea756671f313))

### Chores

- **pipeline**: Rebuild bundle for the limits-waist changes
  ([#193](https://github.com/liatrio-labs/claude-code-gauntlet/pull/193),
  [`4483326`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/448332685a6c04b6ec15189a22d5ea756671f313))

### Documentation

- **code-gauntlet**: Stop restating LIMIT_DEFAULTS numbers in skill docs (#24 req 7)
  ([#193](https://github.com/liatrio-labs/claude-code-gauntlet/pull/193),
  [`4483326`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/448332685a6c04b6ec15189a22d5ea756671f313))

### Features

- **args**: Canonical LIMIT_DEFAULTS at the args waist (#24 req 7)
  ([#193](https://github.com/liatrio-labs/claude-code-gauntlet/pull/193),
  [`4483326`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/448332685a6c04b6ec15189a22d5ea756671f313))

- **args**: Canonical limits defaults and validation at the args waist (#24 sub-PR 1, closes #72)
  ([#193](https://github.com/liatrio-labs/claude-code-gauntlet/pull/193),
  [`4483326`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/448332685a6c04b6ec15189a22d5ea756671f313))

- **stages**: Disclose verify fan-out instead of flooring verifySliceSize
  ([#193](https://github.com/liatrio-labs/claude-code-gauntlet/pull/193),
  [`4483326`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/448332685a6c04b6ec15189a22d5ea756671f313))

### Refactoring

- **stages**: Unify limit fallbacks behind the effective* helpers (#24 req 7)
  ([#193](https://github.com/liatrio-labs/claude-code-gauntlet/pull/193),
  [`4483326`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/448332685a6c04b6ec15189a22d5ea756671f313))


## v3.8.2 (2026-08-16)

### Bug Fixes

- **review-md**: Align REVIEW.md contract with the real parser
  ([#191](https://github.com/liatrio-labs/claude-code-gauntlet/pull/191),
  [`8bdecca`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bdecca1f3c1072ea90ba51bda136be94521622e))

- **review-md**: Close 7 adversarial-review gaps in the config parser and docs
  ([#191](https://github.com/liatrio-labs/claude-code-gauntlet/pull/191),
  [`8bdecca`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bdecca1f3c1072ea90ba51bda136be94521622e))

- **review-md**: Merge duplicate defaults regex and fix legacy-form citation (PR #191 review)
  ([#191](https://github.com/liatrio-labs/claude-code-gauntlet/pull/191),
  [`8bdecca`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bdecca1f3c1072ea90ba51bda136be94521622e))

- **review-md**: One REVIEW.md contract — spec, parsers, and generators agree (#94, #113, #118)
  ([#191](https://github.com/liatrio-labs/claude-code-gauntlet/pull/191),
  [`8bdecca`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bdecca1f3c1072ea90ba51bda136be94521622e))

- **tests**: Narrow the possibly-None regex match in test_review_md_contract
  ([#191](https://github.com/liatrio-labs/claude-code-gauntlet/pull/191),
  [`8bdecca`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bdecca1f3c1072ea90ba51bda136be94521622e))

### Documentation

- **readme**: Align REVIEW.md example with the #94 contract (review finding cross-file-1)
  ([#191](https://github.com/liatrio-labs/claude-code-gauntlet/pull/191),
  [`8bdecca`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bdecca1f3c1072ea90ba51bda136be94521622e))

- **review-md**: Align review-md-practices.md with the real config dialect
  ([#191](https://github.com/liatrio-labs/claude-code-gauntlet/pull/191),
  [`8bdecca`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8bdecca1f3c1072ea90ba51bda136be94521622e))


## v3.8.1 (2026-08-15)

### Bug Fixes

- **pipeline**: Fail loud when every active discovery dimension degrades
  ([#189](https://github.com/liatrio-labs/claude-code-gauntlet/pull/189),
  [`b142105`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b14210588737a289fb5724f9c7f99258230ade3a))

- **pipeline**: Fail loud when every active discovery dimension degrades (#178)
  ([#189](https://github.com/liatrio-labs/claude-code-gauntlet/pull/189),
  [`b142105`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b14210588737a289fb5724f9c7f99258230ade3a))

- **pipeline**: Preserve resume delivery and fail closed on unresolvable scope in the all-degraded
  guard ([#189](https://github.com/liatrio-labs/claude-code-gauntlet/pull/189),
  [`b142105`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b14210588737a289fb5724f9c7f99258230ade3a))

### Continuous Integration

- Retry the pinned Biome download on transient release-CDN errors
  ([#188](https://github.com/liatrio-labs/claude-code-gauntlet/pull/188),
  [`f247760`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f247760eb1256026a2401aeac469f4b313e2dcce))

### Documentation

- Pin the all-degraded bench-classification tracker to #190
  ([#189](https://github.com/liatrio-labs/claude-code-gauntlet/pull/189),
  [`b142105`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b14210588737a289fb5724f9c7f99258230ade3a))

- **bench**: Record the first live subscription smoke (Smoke A)
  ([#183](https://github.com/liatrio-labs/claude-code-gauntlet/pull/183),
  [`25ef15e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/25ef15eee737e7f0c07908f2af01bc7826f41324))

- **readme**: Accuracy, tone, and concision refresh
  ([#186](https://github.com/liatrio-labs/claude-code-gauntlet/pull/186),
  [`f8f4fdf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f8f4fdf88afe32f264f99917053d2781733be85b))

- **readme**: Durable benchmark section — same-judge table, staleness pass
  ([#186](https://github.com/liatrio-labs/claude-code-gauntlet/pull/186),
  [`f8f4fdf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f8f4fdf88afe32f264f99917053d2781733be85b))

### Refactoring

- **pipeline**: Share resolvedPolicy envelope construction across return paths
  ([#189](https://github.com/liatrio-labs/claude-code-gauntlet/pull/189),
  [`b142105`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b14210588737a289fb5724f9c7f99258230ade3a))


## v3.8.0 (2026-08-12)

### Features

- **report**: Generate the Review Dimensions Summary table in code
  ([#180](https://github.com/liatrio-labs/claude-code-gauntlet/pull/180),
  [`87fe09f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/87fe09fdc4a125026096667ac22bac9e9017ff31))

- **report**: Generate the Review Dimensions Summary table in code (#89)
  ([#180](https://github.com/liatrio-labs/claude-code-gauntlet/pull/180),
  [`87fe09f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/87fe09fdc4a125026096667ac22bac9e9017ff31))

### Testing

- **report**: Drop unused DIMENSIONS import flagged by code-quality review
  ([#180](https://github.com/liatrio-labs/claude-code-gauntlet/pull/180),
  [`87fe09f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/87fe09fdc4a125026096667ac22bac9e9017ff31))


## v3.7.4 (2026-08-11)

### Bug Fixes

- **docs**: Correct exemption count in verify-slice-input scan bullet
  ([#177](https://github.com/liatrio-labs/claude-code-gauntlet/pull/177),
  [`1423964`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/14239644de8c99b159fa5f5fa620a6bec1467e48))

### Performance Improvements

- **verify**: Project the slice input to the fields the script consults
  ([#177](https://github.com/liatrio-labs/claude-code-gauntlet/pull/177),
  [`1423964`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/14239644de8c99b159fa5f5fa620a6bec1467e48))

- **verify**: Project the slice input to the fields the script consults (#50 item b)
  ([#177](https://github.com/liatrio-labs/claude-code-gauntlet/pull/177),
  [`1423964`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/14239644de8c99b159fa5f5fa620a6bec1467e48))


## v3.7.3 (2026-08-11)

### Bug Fixes

- **policy**: Dispatch bare model aliases on third-party providers
  ([#179](https://github.com/liatrio-labs/claude-code-gauntlet/pull/179),
  [`b968986`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b96898633442af1b25bb7e471271af74da34fd09))

- **policy**: Keep gateway sessions first-party; truthy provider flags only
  ([#179](https://github.com/liatrio-labs/claude-code-gauntlet/pull/179),
  [`b968986`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b96898633442af1b25bb7e471271af74da34fd09))

### Documentation

- **policy**: Align headless-mode and phase8-delivery with provider-conditional pins
  ([#179](https://github.com/liatrio-labs/claude-code-gauntlet/pull/179),
  [`b968986`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b96898633442af1b25bb7e471271af74da34fd09))


## v3.7.2 (2026-08-11)

### Bug Fixes

- **discover**: Close the finding item schema to undeclared fields
  ([#175](https://github.com/liatrio-labs/claude-code-gauntlet/pull/175),
  [`e19c627`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e19c627fd88ad3c1f544b60e2a08afd9f2161dba))

- **discover**: Close the finding item schema to undeclared fields (#53)
  ([#175](https://github.com/liatrio-labs/claude-code-gauntlet/pull/175),
  [`e19c627`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e19c627fd88ad3c1f544b60e2a08afd9f2161dba))

### Documentation

- Describe closed-schema rejection semantics on every instruction surface
  ([#175](https://github.com/liatrio-labs/claude-code-gauntlet/pull/175),
  [`e19c627`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e19c627fd88ad3c1f544b60e2a08afd9f2161dba))


## v3.7.1 (2026-08-11)

### Bug Fixes

- **verify**: Correct the argv-quoting doc claims and the test shell scanner
  ([#174](https://github.com/liatrio-labs/claude-code-gauntlet/pull/174),
  [`348681f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/348681fccd8e6f36e727963c8de3eafafeb0cc6b))

- **verify**: Quote argv tokens in pinned executor commands
  ([#174](https://github.com/liatrio-labs/claude-code-gauntlet/pull/174),
  [`348681f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/348681fccd8e6f36e727963c8de3eafafeb0cc6b))

- **verify**: Quote argv tokens in pinned executor commands (#75)
  ([#174](https://github.com/liatrio-labs/claude-code-gauntlet/pull/174),
  [`348681f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/348681fccd8e6f36e727963c8de3eafafeb0cc6b))


## v3.7.0 (2026-08-11)

### Bug Fixes

- **docs**: Sync verify-stage receipt docs with input-checksum guard; add retry-recovery test
  ([#171](https://github.com/liatrio-labs/claude-code-gauntlet/pull/171),
  [`6a5782f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6a5782fb746bcbd4e2458d3985ea97ad59f7fddc))

- **lint**: Exclude byte-exact slice-recovery fixtures from check-json
  ([#171](https://github.com/liatrio-labs/claude-code-gauntlet/pull/171),
  [`6a5782f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6a5782fb746bcbd4e2458d3985ea97ad59f7fddc))

- **verify**: Pin the receipt failure envelope and use JSON's whitespace set
  ([#171](https://github.com/liatrio-labs/claude-code-gauntlet/pull/171),
  [`6a5782f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6a5782fb746bcbd4e2458d3985ea97ad59f7fddc))

- **verify**: Recover a slice input whose only defect is trailing closing punctuation
  ([#171](https://github.com/liatrio-labs/claude-code-gauntlet/pull/171),
  [`6a5782f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6a5782fb746bcbd4e2458d3985ea97ad59f7fddc))

- **verify**: Shape-check input_recovery and pin the inputProof ledger invariants
  ([#171](https://github.com/liatrio-labs/claude-code-gauntlet/pull/171),
  [`6a5782f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6a5782fb746bcbd4e2458d3985ea97ad59f7fddc))

- **verify**: Slice-input integrity — trailing-byte recovery + cross-runtime content proof (#69)
  ([#171](https://github.com/liatrio-labs/claude-code-gauntlet/pull/171),
  [`6a5782f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6a5782fb746bcbd4e2458d3985ea97ad59f7fddc))

### Chores

- **ci**: Ratchet coverage floors to CI-measured headroom
  ([#171](https://github.com/liatrio-labs/claude-code-gauntlet/pull/171),
  [`6a5782f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6a5782fb746bcbd4e2458d3985ea97ad59f7fddc))

### Features

- **verify**: Prove each slice input against what the stage dispatched (#69, #25)
  ([#171](https://github.com/liatrio-labs/claude-code-gauntlet/pull/171),
  [`6a5782f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6a5782fb746bcbd4e2458d3985ea97ad59f7fddc))

- **verify**: Report a slice-input content proof in the receipt (#69, #25)
  ([#171](https://github.com/liatrio-labs/claude-code-gauntlet/pull/171),
  [`6a5782f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6a5782fb746bcbd4e2458d3985ea97ad59f7fddc))

### Testing

- **parity**: Pin the slice-input content proof across both runtimes
  ([#171](https://github.com/liatrio-labs/claude-code-gauntlet/pull/171),
  [`6a5782f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/6a5782fb746bcbd4e2458d3985ea97ad59f7fddc))


## v3.6.6 (2026-08-10)

### Bug Fixes

- **scripts**: Decode git's encoded diff header paths (#134, #162)
  ([#170](https://github.com/liatrio-labs/claude-code-gauntlet/pull/170),
  [`adeb0d7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/adeb0d708253cb0aa5427c4c3612f75da654fb3c))

- **scripts**: One diff walk for verify, and GitLab-shaped headers (#134, #162)
  ([#170](https://github.com/liatrio-labs/claude-code-gauntlet/pull/170),
  [`adeb0d7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/adeb0d708253cb0aa5427c4c3612f75da654fb3c))

- **verify**: Shared diff-line walk + GitLab-shape parsing for parse_diff_lines (#134, #162)
  ([#170](https://github.com/liatrio-labs/claude-code-gauntlet/pull/170),
  [`adeb0d7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/adeb0d708253cb0aa5427c4c3612f75da654fb3c))


## v3.6.5 (2026-08-10)

### Bug Fixes

- **post-review**: Gate GitLab position payloads against parser ground truth (#131)
  ([#168](https://github.com/liatrio-labs/claude-code-gauntlet/pull/168),
  [`ca1828b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ca1828b23a3cfa77ef721350dcf778fc53fdcc2f))

- **scripts**: Gate the whole GitLab position shape, not four of its keys
  ([#168](https://github.com/liatrio-labs/claude-code-gauntlet/pull/168),
  [`ca1828b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ca1828b23a3cfa77ef721350dcf778fc53fdcc2f))

- **scripts**: Validate the GitLab position shape in dry-run and live
  ([#168](https://github.com/liatrio-labs/claude-code-gauntlet/pull/168),
  [`ca1828b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ca1828b23a3cfa77ef721350dcf778fc53fdcc2f))

### Documentation

- **post-review**: Say "nothing NEW" in the module's exit-status contract
  ([#168](https://github.com/liatrio-labs/claude-code-gauntlet/pull/168),
  [`ca1828b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ca1828b23a3cfa77ef721350dcf778fc53fdcc2f))

### Testing

- **post-review**: Re-pin NEW_FILE_KEY to the path added.diff actually records
  ([#168](https://github.com/liatrio-labs/claude-code-gauntlet/pull/168),
  [`ca1828b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ca1828b23a3cfa77ef721350dcf778fc53fdcc2f))


## v3.6.4 (2026-08-10)

### Bug Fixes

- **marker**: Add a per-finding delivery marker wire format
  ([#169](https://github.com/liatrio-labs/claude-code-gauntlet/pull/169),
  [`c70456d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c70456de2e6f52735a85f759127828190a652a2d))

- **post-review**: Dedup GitLab inline discussions on rerun via finding markers (#132)
  ([#169](https://github.com/liatrio-labs/claude-code-gauntlet/pull/169),
  [`c70456d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c70456de2e6f52735a85f759127828190a652a2d))

- **post-review**: Do not repost inline discussions on a GitLab rerun
  ([#169](https://github.com/liatrio-labs/claude-code-gauntlet/pull/169),
  [`c70456d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c70456de2e6f52735a85f759127828190a652a2d))

- **post-review**: Keep the dry-run promise and the marker honest
  ([#169](https://github.com/liatrio-labs/claude-code-gauntlet/pull/169),
  [`c70456d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c70456de2e6f52735a85f759127828190a652a2d))

### Testing

- **post-review**: Pin the plain glab mr diff contract with honest fixtures (#133)
  ([#167](https://github.com/liatrio-labs/claude-code-gauntlet/pull/167),
  [`8b85372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b85372a2c7ae2cc353eca53cfc1c99d6505abfc))

- **post_review**: Defend the glab fixtures' bytes with an assertion
  ([#167](https://github.com/liatrio-labs/claude-code-gauntlet/pull/167),
  [`8b85372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b85372a2c7ae2cc353eca53cfc1c99d6505abfc))

- **post_review**: Pin the glab mr diff output shape with fixtures
  ([#167](https://github.com/liatrio-labs/claude-code-gauntlet/pull/167),
  [`8b85372`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b85372a2c7ae2cc353eca53cfc1c99d6505abfc))


## v3.6.3 (2026-08-10)

### Bug Fixes

- **scripts**: Make materialize() keep its own never-raises promise
  ([#166](https://github.com/liatrio-labs/claude-code-gauntlet/pull/166),
  [`5f8b381`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5f8b3817ea8b1e36fffee65e962b48c329771cdb))

- **scripts**: Make materialize() self-guarding so its never-raises contract is true (#141)
  ([#166](https://github.com/liatrio-labs/claude-code-gauntlet/pull/166),
  [`5f8b381`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5f8b3817ea8b1e36fffee65e962b48c329771cdb))

### Chores

- **deps**: Bump the actions group with 2 updates
  ([#160](https://github.com/liatrio-labs/claude-code-gauntlet/pull/160),
  [`d2e1a64`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d2e1a64713c8d9aae07c71a4e97f9b362d1b385a))

### Testing

- **materialize**: Pin the whole guard receipt, not two of its fields
  ([#166](https://github.com/liatrio-labs/claude-code-gauntlet/pull/166),
  [`5f8b381`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5f8b3817ea8b1e36fffee65e962b48c329771cdb))


## v3.6.2 (2026-08-10)

### Bug Fixes

- **build**: Exercise unsafeImports' throw wiring, not just the pure scan
  ([#159](https://github.com/liatrio-labs/claude-code-gauntlet/pull/159),
  [`b2117fb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b2117fbcce891b609fdcbc8e1690a2e55b4cab69))

- **build**: Fail the build on a non-relative import in src/
  ([#159](https://github.com/liatrio-labs/claude-code-gauntlet/pull/159),
  [`b2117fb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b2117fbcce891b609fdcbc8e1690a2e55b4cab69))

- **build**: Fail the build on a non-relative import in src/ (#137)
  ([#159](https://github.com/liatrio-labs/claude-code-gauntlet/pull/159),
  [`b2117fb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b2117fbcce891b609fdcbc8e1690a2e55b4cab69))

- **build**: Reject a side-effect import even when its specifier is relative
  ([#159](https://github.com/liatrio-labs/claude-code-gauntlet/pull/159),
  [`b2117fb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b2117fbcce891b609fdcbc8e1690a2e55b4cab69))

### Documentation

- Document plugin validate as a contributor gate
  ([#159](https://github.com/liatrio-labs/claude-code-gauntlet/pull/159),
  [`b2117fb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b2117fbcce891b609fdcbc8e1690a2e55b4cab69))

- Document plugin validate as a contributor gate
  ([#157](https://github.com/liatrio-labs/claude-code-gauntlet/pull/157),
  [`c5f45f2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c5f45f2d68015a20fb578cb59fa640471881f361))

- Document plugin validate as a contributor gate (#116)
  ([#157](https://github.com/liatrio-labs/claude-code-gauntlet/pull/157),
  [`c5f45f2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c5f45f2d68015a20fb578cb59fa640471881f361))

### Refactoring

- **workflows**: Remove dead resolvePolicy note field
  ([#159](https://github.com/liatrio-labs/claude-code-gauntlet/pull/159),
  [`b2117fb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b2117fbcce891b609fdcbc8e1690a2e55b4cab69))

- **workflows**: Remove dead resolvePolicy note field
  ([#157](https://github.com/liatrio-labs/claude-code-gauntlet/pull/157),
  [`c5f45f2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/c5f45f2d68015a20fb578cb59fa640471881f361))

- **workflows**: Remove dead resolvePolicy note field (#114)
  ([#156](https://github.com/liatrio-labs/claude-code-gauntlet/pull/156),
  [`0a6b40e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0a6b40e5f42e624efcf23e6adf157fb39ec799a2))


## v3.6.1 (2026-08-09)

### Bug Fixes

- **agents**: Make complete-read shared-context bullet conditional
  ([#155](https://github.com/liatrio-labs/claude-code-gauntlet/pull/155),
  [`5224fe0`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5224fe0132ebd16ea8161448a45ee62aa070cb72))


## v3.6.0 (2026-08-08)

### Bug Fixes

- Sanitize and bound post_review echoed comment fields (#122)
  ([#154](https://github.com/liatrio-labs/claude-code-gauntlet/pull/154),
  [`2735353`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/273535329eff608034db6209cc8a4b32f02962f6))

- **post_review**: Address review findings for cited-rule rendering
  ([#154](https://github.com/liatrio-labs/claude-code-gauntlet/pull/154),
  [`2735353`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/273535329eff608034db6209cc8a4b32f02962f6))

- **post_review**: Bound and sanitize echoed comment fields
  ([#154](https://github.com/liatrio-labs/claude-code-gauntlet/pull/154),
  [`2735353`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/273535329eff608034db6209cc8a4b32f02962f6))

- **post_review**: Strip CR and drop CodeQL C0 range
  ([#154](https://github.com/liatrio-labs/claude-code-gauntlet/pull/154),
  [`2735353`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/273535329eff608034db6209cc8a4b32f02962f6))

### Documentation

- Narrow README injection-defense claim to match post_review
  ([#154](https://github.com/liatrio-labs/claude-code-gauntlet/pull/154),
  [`2735353`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/273535329eff608034db6209cc8a4b32f02962f6))

### Features

- **post_review**: Add outbound sanitize/redact/cap/fence helpers
  ([#154](https://github.com/liatrio-labs/claude-code-gauntlet/pull/154),
  [`2735353`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/273535329eff608034db6209cc8a4b32f02962f6))

### Testing

- **post_review**: Hardcode fence expectations for mutation proof
  ([#154](https://github.com/liatrio-labs/claude-code-gauntlet/pull/154),
  [`2735353`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/273535329eff608034db6209cc8a4b32f02962f6))


## v3.5.2 (2026-08-07)

### Bug Fixes

- **args**: Absolute-harden provenance-only repoRoot
  ([#152](https://github.com/liatrio-labs/claude-code-gauntlet/pull/152),
  [`300ddef`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/300ddeff9932e583ff828cc79a17c04253057689))

- **args**: Absolute-harden provenance-only repoRoot (#81)
  ([#152](https://github.com/liatrio-labs/claude-code-gauntlet/pull/152),
  [`300ddef`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/300ddeff9932e583ff828cc79a17c04253057689))

### Refactoring

- **args**: Merge absolute path guards for outputDir and repoRoot
  ([#152](https://github.com/liatrio-labs/claude-code-gauntlet/pull/152),
  [`300ddef`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/300ddeff9932e583ff828cc79a17c04253057689))


## v3.5.1 (2026-08-07)

### Bug Fixes

- Give Cursor Cloud VMs a build-time toolchain fix instead of deleted prose (#98)
  ([#151](https://github.com/liatrio-labs/claude-code-gauntlet/pull/151),
  [`da495f6`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/da495f6a796a312fb6e530c0dee60d00b87905e5))


## v3.5.0 (2026-08-07)

### Features

- Persist outputDir-prefix fence for planned and writer paths (#148)
  ([#150](https://github.com/liatrio-labs/claude-code-gauntlet/pull/150),
  [`3608a60`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3608a60c9f27b39d98930db520e1e312ee35fd8e))

- **workflows**: Confine Persist paths under absolute outputDir
  ([#150](https://github.com/liatrio-labs/claude-code-gauntlet/pull/150),
  [`3608a60`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3608a60c9f27b39d98930db520e1e312ee35fd8e))

### Testing

- **workflows**: Cover derived Persist path fences
  ([#150](https://github.com/liatrio-labs/claude-code-gauntlet/pull/150),
  [`3608a60`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3608a60c9f27b39d98930db520e1e312ee35fd8e))


## v3.4.0 (2026-08-07)

### Bug Fixes

- Contain review artifacts in a single ignored output dir (#86)
  ([#149](https://github.com/liatrio-labs/claude-code-gauntlet/pull/149),
  [`ccd8dcc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccd8dccff161806b9d38f247a026e0e7367a6a71))

- **args**: Reject non-absolute outputDir
  ([#149](https://github.com/liatrio-labs/claude-code-gauntlet/pull/149),
  [`ccd8dcc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccd8dccff161806b9d38f247a026e0e7367a6a71))

- **scripts**: Address #86 PR review and lint failures
  ([#149](https://github.com/liatrio-labs/claude-code-gauntlet/pull/149),
  [`ccd8dcc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccd8dccff161806b9d38f247a026e0e7367a6a71))

- **skill**: Phase 1 ensure_output_dir; drop Composite A gitignore
  ([#149](https://github.com/liatrio-labs/claude-code-gauntlet/pull/149),
  [`ccd8dcc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccd8dccff161806b9d38f247a026e0e7367a6a71))

### Documentation

- Markdown delivery is path-surface only
  ([#149](https://github.com/liatrio-labs/claude-code-gauntlet/pull/149),
  [`ccd8dcc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccd8dccff161806b9d38f247a026e0e7367a6a71))

### Features

- **scripts**: Ensure_output_dir containment gate
  ([#149](https://github.com/liatrio-labs/claude-code-gauntlet/pull/149),
  [`ccd8dcc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccd8dccff161806b9d38f247a026e0e7367a6a71))

### Testing

- Pin output-dir containment and no-write markdown delivery
  ([#149](https://github.com/liatrio-labs/claude-code-gauntlet/pull/149),
  [`ccd8dcc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ccd8dccff161806b9d38f247a026e0e7367a6a71))


## v3.3.14 (2026-08-06)

### Bug Fixes

- **bench**: G3 degrade regex + retry archive for --check (#57, #85)
  ([#147](https://github.com/liatrio-labs/claude-code-gauntlet/pull/147),
  [`140bee2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/140bee2ed06e084ca95846715216d77ae52ebcf0))

- **bench**: Narrow G3 degrade regex and archive superseded wf records on retry
  ([#147](https://github.com/liatrio-labs/claude-code-gauntlet/pull/147),
  [`140bee2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/140bee2ed06e084ca95846715216d77ae52ebcf0))

### Chores

- Re-trigger CI after Actions recovery
  ([#147](https://github.com/liatrio-labs/claude-code-gauntlet/pull/147),
  [`140bee2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/140bee2ed06e084ca95846715216d77ae52ebcf0))

### Documentation

- Pin delivery vs report finding vocabularies (#64)
  ([#144](https://github.com/liatrio-labs/claude-code-gauntlet/pull/144),
  [`09970a2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/09970a29b6dcadd33037041d274747d523baacd6))

- **agents**: Write apostrophes literally in contract examples
  ([#145](https://github.com/liatrio-labs/claude-code-gauntlet/pull/145),
  [`d8b938f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d8b938fc4d2a54a6ef3073f6575afc48a579b032))

- **agents**: Write apostrophes literally in contract examples (#68)
  ([#145](https://github.com/liatrio-labs/claude-code-gauntlet/pull/145),
  [`d8b938f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d8b938fc4d2a54a6ef3073f6575afc48a579b032))

- **skills**: Name delivery vs report finding vocabularies
  ([#144](https://github.com/liatrio-labs/claude-code-gauntlet/pull/144),
  [`09970a2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/09970a29b6dcadd33037041d274747d523baacd6))

### Testing

- Assert delivery-guide JSON example has non-empty findings
  ([#144](https://github.com/liatrio-labs/claude-code-gauntlet/pull/144),
  [`09970a2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/09970a29b6dcadd33037041d274747d523baacd6))

- Make delivery guide JSON assertion type-safe
  ([#144](https://github.com/liatrio-labs/claude-code-gauntlet/pull/144),
  [`09970a2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/09970a29b6dcadd33037041d274747d523baacd6))

- Pin delivery vs report vocabulary to _FIELD_RENAMES
  ([#144](https://github.com/liatrio-labs/claude-code-gauntlet/pull/144),
  [`09970a2`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/09970a29b6dcadd33037041d274747d523baacd6))

- Sharpen the unicode-escape guard's comment and advice
  ([#145](https://github.com/liatrio-labs/claude-code-gauntlet/pull/145),
  [`d8b938f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/d8b938fc4d2a54a6ef3073f6575afc48a579b032))


## v3.3.13 (2026-08-05)

### Bug Fixes

- Restore await_workflow AGENTS rationale and raise byte ratchet
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

### Chores

- Allow Octo in README cspell override
  ([#140](https://github.com/liatrio-labs/claude-code-gauntlet/pull/140),
  [`b884c43`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b884c430dbbcebb75aa021cc52550bb9129373b9))

- **deps**: Bump the actions group with 8 updates
  ([#139](https://github.com/liatrio-labs/claude-code-gauntlet/pull/139),
  [`a451c58`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a451c5817ecad1bb024fee0d6d51bc69e85637bb))

### Code Style

- **bench**: Ruff-format dark CSS string concat in report.py
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

- **tests**: Satisfy full verification gates
  ([#142](https://github.com/liatrio-labs/claude-code-gauntlet/pull/142),
  [`3a56dfc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a56dfc8453fefcc13a21e54cfdbeed991615dd6))

### Continuous Integration

- Add Dependabot for Actions and gate workflows with zizmor
  ([#138](https://github.com/liatrio-labs/claude-code-gauntlet/pull/138),
  [`0d64292`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0d64292b2366593c0853c9b91c801befc299e150))

- Add OpenSSF Scorecard workflow with SARIF publish
  ([#140](https://github.com/liatrio-labs/claude-code-gauntlet/pull/140),
  [`b884c43`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b884c430dbbcebb75aa021cc52550bb9129373b9))

- Clarify upload-sarif pin comment as v3.37.6
  ([#140](https://github.com/liatrio-labs/claude-code-gauntlet/pull/140),
  [`b884c43`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b884c430dbbcebb75aa021cc52550bb9129373b9))

- Exact-pin pip in coverage gate legs
  ([#138](https://github.com/liatrio-labs/claude-code-gauntlet/pull/138),
  [`0d64292`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0d64292b2366593c0853c9b91c801befc299e150))

- Harden Actions supply chain (SHA pins, Dependabot, zizmor)
  ([#138](https://github.com/liatrio-labs/claude-code-gauntlet/pull/138),
  [`0d64292`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0d64292b2366593c0853c9b91c801befc299e150))

- Pin in-workflow package installs and smoke CLI via npm
  ([#138](https://github.com/liatrio-labs/claude-code-gauntlet/pull/138),
  [`0d64292`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0d64292b2366593c0853c9b91c801befc299e150))

- Publish OpenSSF Scorecard after supply-chain hardening
  ([#140](https://github.com/liatrio-labs/claude-code-gauntlet/pull/140),
  [`b884c43`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b884c430dbbcebb75aa021cc52550bb9129373b9))

- SHA-pin Actions uses, persist-credentials, top-level permissions
  ([#138](https://github.com/liatrio-labs/claude-code-gauntlet/pull/138),
  [`0d64292`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0d64292b2366593c0853c9b91c801befc299e150))

### Documentation

- Add OpenSSF Scorecard badge with solo-maintainer honesty note
  ([#140](https://github.com/liatrio-labs/claude-code-gauntlet/pull/140),
  [`b884c43`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/b884c430dbbcebb75aa021cc52550bb9129373b9))

- Record #110 consolidations and stages preamble decline
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

- **bench**: Record smoke CLI npm pin and checkpoint bump policy
  ([#138](https://github.com/liatrio-labs/claude-code-gauntlet/pull/138),
  [`0d64292`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/0d64292b2366593c0853c9b91c801befc299e150))

- **tests**: Justify #110 AGENTS.md byte ratchet raise
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

### Refactoring

- Consolidate accidental duplications (#110)
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

- Share CLI result writes and pin stderr summaries
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

- Unify merge-findings brace scanners in both runtimes
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

- **bench**: Emit dark-mode CSS variables from one map
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

- **bench**: Share transcript content-block walk in profile_run
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

- **bench**: Share wf_*.json baseline filter between copier and parser
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

- **tests**: Share assemble_artifacts hard-failure assertion helper
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

### Testing

- Strengthen overstated claim tests (#109)
  ([#142](https://github.com/liatrio-labs/claude-code-gauntlet/pull/142),
  [`3a56dfc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a56dfc8453fefcc13a21e54cfdbeed991615dd6))

- Use mkdtemp for the new --output stdout pins
  ([#143](https://github.com/liatrio-labs/claude-code-gauntlet/pull/143),
  [`e7b42b4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e7b42b47bf2d6b135d88cb229a91252836aa24f7))

- **materialize**: Pin main() unexpected-exception receipt; reword happy-path
  ([#142](https://github.com/liatrio-labs/claude-code-gauntlet/pull/142),
  [`3a56dfc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a56dfc8453fefcc13a21e54cfdbeed991615dd6))

- **post_review**: Pin valid_lines=None skip-diag branch; rename empty-map case
  ([#142](https://github.com/liatrio-labs/claude-code-gauntlet/pull/142),
  [`3a56dfc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a56dfc8453fefcc13a21e54cfdbeed991615dd6))

- **verify_findings**: Assert grep fast path skips git grep
  ([#142](https://github.com/liatrio-labs/claude-code-gauntlet/pull/142),
  [`3a56dfc`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/3a56dfc8453fefcc13a21e54cfdbeed991615dd6))


## v3.3.12 (2026-08-04)

### Bug Fixes

- **workflows**: Drop unused bindings so Biome noUnusedVariables is green
  ([#136](https://github.com/liatrio-labs/claude-code-gauntlet/pull/136),
  [`68e1f3d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68e1f3d038b541373770aafe2d59f47f0525bbc3))

### Continuous Integration

- Add checksum-pinned Biome js-lint job and required-check freeze
  ([#136](https://github.com/liatrio-labs/claude-code-gauntlet/pull/136),
  [`68e1f3d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68e1f3d038b541373770aafe2d59f47f0525bbc3))

- Gate workflows JS on checksum-pinned Biome lint (#105)
  ([#136](https://github.com/liatrio-labs/claude-code-gauntlet/pull/136),
  [`68e1f3d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68e1f3d038b541373770aafe2d59f47f0525bbc3))

### Documentation

- Correct shipped-runtime tooling boundary (no Node builtins)
  ([#136](https://github.com/liatrio-labs/claude-code-gauntlet/pull/136),
  [`68e1f3d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68e1f3d038b541373770aafe2d59f47f0525bbc3))

- **tooling**: Adopt Biome config and restate no-npm CI-binary boundary
  ([#136](https://github.com/liatrio-labs/claude-code-gauntlet/pull/136),
  [`68e1f3d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68e1f3d038b541373770aafe2d59f47f0525bbc3))

### Testing

- Document AGENTS budget ratchet for #105 Biome docs
  ([#136](https://github.com/liatrio-labs/claude-code-gauntlet/pull/136),
  [`68e1f3d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68e1f3d038b541373770aafe2d59f47f0525bbc3))

- Ratchet AGENTS budget and exempt Biome rule id
  ([#136](https://github.com/liatrio-labs/claude-code-gauntlet/pull/136),
  [`68e1f3d`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/68e1f3d038b541373770aafe2d59f47f0525bbc3))


## v3.3.11 (2026-08-04)

### Bug Fixes

- **scripts**: Anchor renamed-file positions to the pre-rename old_path
  ([#135](https://github.com/liatrio-labs/claude-code-gauntlet/pull/135),
  [`02ac1c5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/02ac1c51c1545c516b336000c84048f01884dfde))

- **scripts**: GitLab inline delivery — send old_line, real glab added-file detection,
  fault-tolerant posting ([#135](https://github.com/liatrio-labs/claude-code-gauntlet/pull/135),
  [`02ac1c5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/02ac1c51c1545c516b336000c84048f01884dfde))

- **scripts**: Keep real a/ and b/ directories in GitLab paths
  ([#135](https://github.com/liatrio-labs/claude-code-gauntlet/pull/135),
  [`02ac1c5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/02ac1c51c1545c516b336000c84048f01884dfde))

- **scripts**: Repair GitLab inline MR discussion delivery (#127, #130)
  ([#135](https://github.com/liatrio-labs/claude-code-gauntlet/pull/135),
  [`02ac1c5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/02ac1c51c1545c516b336000c84048f01884dfde))

- **scripts**: Split diffs on newlines only; pin budget edge cases
  ([#135](https://github.com/liatrio-labs/claude-code-gauntlet/pull/135),
  [`02ac1c5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/02ac1c51c1545c516b336000c84048f01884dfde))

- **scripts**: Stop is_new_file's stripped fallback from misreporting real a/-rooted files as new
  ([#135](https://github.com/liatrio-labs/claude-code-gauntlet/pull/135),
  [`02ac1c5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/02ac1c51c1545c516b336000c84048f01884dfde))

- **scripts**: Suspend diff header matching inside hunk bodies; normalize finding paths
  ([#135](https://github.com/liatrio-labs/claude-code-gauntlet/pull/135),
  [`02ac1c5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/02ac1c51c1545c516b336000c84048f01884dfde))

### Chores

- **ci**: Raise scripts coverage floor to 91.7 from PR #135 CI headroom
  ([#135](https://github.com/liatrio-labs/claude-code-gauntlet/pull/135),
  [`02ac1c5`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/02ac1c51c1545c516b336000c84048f01884dfde))


## v3.3.10 (2026-08-04)

### Bug Fixes

- Address PR #129 review comments
  ([#129](https://github.com/liatrio-labs/claude-code-gauntlet/pull/129),
  [`93a7d6c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/93a7d6c7af4a571cfd20c7a511e918ca5f1d15c4))

### Chores

- **tooling**: Gate ruff and mypy via pre-commit (#104 part B)
  ([#129](https://github.com/liatrio-labs/claude-code-gauntlet/pull/129),
  [`93a7d6c`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/93a7d6c7af4a571cfd20c7a511e918ca5f1d15c4))


## v3.3.9 (2026-08-03)

### Bug Fixes

- **bench**: Address PR #128 review nits
  ([#128](https://github.com/liatrio-labs/claude-code-gauntlet/pull/128),
  [`1864baf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1864baf336b57d4c27e5c7ab981c0832b66a93c9))

### Chores

- **tooling**: Add ruff and mypy config for #104
  ([#128](https://github.com/liatrio-labs/claude-code-gauntlet/pull/128),
  [`1864baf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1864baf336b57d4c27e5c7ab981c0832b66a93c9))

- **tooling**: Apply safe ruff --fix under locked select
  ([#128](https://github.com/liatrio-labs/claude-code-gauntlet/pull/128),
  [`1864baf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1864baf336b57d4c27e5c7ab981c0832b66a93c9))

- **tooling**: Ruff config, format, and safe autofix (#104 part A)
  ([#128](https://github.com/liatrio-labs/claude-code-gauntlet/pull/128),
  [`1864baf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1864baf336b57d4c27e5c7ab981c0832b66a93c9))

### Code Style

- Apply ruff format across Python tree
  ([#128](https://github.com/liatrio-labs/claude-code-gauntlet/pull/128),
  [`1864baf`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1864baf336b57d4c27e5c7ab981c0832b66a93c9))


## v3.3.8 (2026-08-03)

### Bug Fixes

- **ci**: Address #126 review — pin sync, exempt tripwire, floors wording
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))

- **test**: Correct AGENTS byte ratchet mangled by underscore replace
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))

### Build System

- Add [project]-less pyproject for coverage config and CI pin group
  ([#125](https://github.com/liatrio-labs/claude-code-gauntlet/pull/125),
  [`e943478`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e9434782bd176efba8e31d95a535ce1270fd71f4))

- Measure subprocesses via coverage patch=subprocess
  ([#125](https://github.com/liatrio-labs/claude-code-gauntlet/pull/125),
  [`e943478`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e9434782bd176efba8e31d95a535ce1270fd71f4))

### Chores

- Gitignore coverage data files
  ([#125](https://github.com/liatrio-labs/claude-code-gauntlet/pull/125),
  [`e943478`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e9434782bd176efba8e31d95a535ce1270fd71f4))

### Continuous Integration

- Gate JS coverage with floors, allowlist, and presence (#103)
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))

- Gate JS coverage with floors, allowlist, and presence check
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))

- Gate Python coverage on 3.12 legs for scripts/ and bench/ (#102)
  ([#125](https://github.com/liatrio-labs/claude-code-gauntlet/pull/125),
  [`e943478`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e9434782bd176efba8e31d95a535ce1270fd71f4))

- Gate python coverage on the 3.12 legs of test and bench-tests
  ([#125](https://github.com/liatrio-labs/claude-code-gauntlet/pull/125),
  [`e943478`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e9434782bd176efba8e31d95a535ce1270fd71f4))

- Re-pin JS branch coverage floor to 82.3 from first green CI
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))

- Re-pin scripts coverage floor to 91.3 from first green 3.12 run
  ([#125](https://github.com/liatrio-labs/claude-code-gauntlet/pull/125),
  [`e943478`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e9434782bd176efba8e31d95a535ce1270fd71f4))

### Documentation

- Cross-reference the pytest-stack pin surface in pre-commit config
  ([#125](https://github.com/liatrio-labs/claude-code-gauntlet/pull/125),
  [`e943478`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e9434782bd176efba8e31d95a535ce1270fd71f4))

- Point CONTRIBUTING at AGENTS coverage gates; pin Node 24.18.0
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))

- Record coverage gate, thresholds, and CI-tooling stdlib carve-out
  ([#125](https://github.com/liatrio-labs/claude-code-gauntlet/pull/125),
  [`e943478`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/e9434782bd176efba8e31d95a535ce1270fd71f4))

- Unify coverage gates block and document JS floors
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))

- **security**: Record trust-boundaries posture for repo-supplied rule text (#82)
  ([#121](https://github.com/liatrio-labs/claude-code-gauntlet/pull/121),
  [`f888108`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/f8881082dac500054b397802c406933d4a51a036))

### Testing

- **ci**: Pin coverage gate command identity AGENTS↔ci.yml
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))

- **coverage**: Reject empty JS coverage scope
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))

- **parity**: Cover type_design dimension routing both ways
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))

- **workflows**: Add coverage presence check against scope allowlist
  ([#126](https://github.com/liatrio-labs/claude-code-gauntlet/pull/126),
  [`9a66910`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9a66910e62a93d2f10935a6d6cbd0c42f4ecfa83))


## v3.3.7 (2026-08-01)

### Bug Fixes

- **workflows**: Fail build when ORDER drifts from src/*.js
  ([#120](https://github.com/liatrio-labs/claude-code-gauntlet/pull/120),
  [`cbbfc72`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cbbfc72c18e8a3b8dfda1bd02ca99340db06a760))

- **workflows**: Fail the build when ORDER omits or invents a src module
  ([#120](https://github.com/liatrio-labs/claude-code-gauntlet/pull/120),
  [`cbbfc72`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cbbfc72c18e8a3b8dfda1bd02ca99340db06a760))

- **workflows**: Reject a module listed twice in ORDER
  ([#120](https://github.com/liatrio-labs/claude-code-gauntlet/pull/120),
  [`cbbfc72`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cbbfc72c18e8a3b8dfda1bd02ca99340db06a760))

### Chores

- **docs**: Evict session scratch from docs/ and guard the tracked doc surface
  ([#120](https://github.com/liatrio-labs/claude-code-gauntlet/pull/120),
  [`cbbfc72`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cbbfc72c18e8a3b8dfda1bd02ca99340db06a760))

### Documentation

- Design the build.js ORDER completeness guard
  ([#120](https://github.com/liatrio-labs/claude-code-gauntlet/pull/120),
  [`cbbfc72`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cbbfc72c18e8a3b8dfda1bd02ca99340db06a760))

- Plan the build.js ORDER completeness guard
  ([#120](https://github.com/liatrio-labs/claude-code-gauntlet/pull/120),
  [`cbbfc72`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cbbfc72c18e8a3b8dfda1bd02ca99340db06a760))

### Testing

- **workflows**: Prove orderMismatches catches ORDER↔disk drift
  ([#120](https://github.com/liatrio-labs/claude-code-gauntlet/pull/120),
  [`cbbfc72`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cbbfc72c18e8a3b8dfda1bd02ca99340db06a760))


## v3.3.6 (2026-07-31)

### Bug Fixes

- **docs**: Address PR #119 review comments on guards and delivery
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **docs**: Apply mechanical v2→v3 residue corrections
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **docs**: Correct Task 6 summarize contracts
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **tests**: Guard verify-receipt seed row in registry presence test
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **tests**: Make the three #37 guards able to fail
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

### Chores

- Ignore .worktrees for isolated issue execution
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **workflows**: Refresh pipeline.js after src comment edits
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

### Documentation

- **audit**: Adjudicate #37 adversarial residue findings
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **audit**: Close §6 broader-guards Task 7 follow-up
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **audit**: Finalize #37 residue inventory and guards assessment
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **audit**: Link deferred #37 residue to filed issues
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **audit**: Reconcile adversarial residue accounting
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **audit**: Record canonical containment probe
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **audit**: Record the guard repairs and the two exports they surfaced
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **audit**: Skeleton v3 residue inventory and detector baseline
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **audit**: V2→v3 residue inventory, string registry, and CI guards
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

### Testing

- **docs**: Add machine-parsed string registry and presence CI
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **skills**: Guard references/ against silent orphans
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))

- **workflows**: Guard export functions against silent dead paths
  ([#119](https://github.com/liatrio-labs/claude-code-gauntlet/pull/119),
  [`5d0a797`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5d0a7979ebb93452f746165a8255fe8e6e595a0c))


## v3.3.5 (2026-07-31)

### Bug Fixes

- **ci**: Durable merge rules — required checks, freeze list, release STS pin
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))

- **docs**: Retarget rules citations and assert quotations resolve
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))

- **release**: Pin main-semantic-release STS to release.yml via OIDC claim
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))

### Documentation

- Normalize durable merge planning markdown
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))

- Note that merges to main are CI-gated by the branch ruleset
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))

- **audit**: Land the #55 engineering audit — inventory, register, and 59 verified comment
  corrections ([#111](https://github.com/liatrio-labs/claude-code-gauntlet/pull/111),
  [`1ce6e1b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1ce6e1b883f432539b8b06cd6db261eb3ae4cec7))

- **plan**: Implement durable merge rules for #58 and #108
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))

- **spec**: Design durable merge rules for #58 and #108
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))

### Testing

- **ci**: Freeze required PR check-run names for ruleset 16049246
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))

- **rules**: Assert ruleset naming in function docstring
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))

- **rules**: Harden final merge-rule guards
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))

- **rules**: Scrub emission residue across every tracked AGENTS/CLAUDE pair
  ([#112](https://github.com/liatrio-labs/claude-code-gauntlet/pull/112),
  [`7889940`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/7889940fac67639bf1daf9fafcbff98977283a88))


## v3.3.4 (2026-07-30)

### Bug Fixes

- **persist**: Carry the artifacts home in the return, not through a model
  ([#100](https://github.com/liatrio-labs/claude-code-gauntlet/pull/100),
  [`93ed5bb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/93ed5bbe3a6e98819ec095b95d3474079a3546a0))

- **persist**: Give both channels one serializer, and honour returnPrimaries on its own
  ([#100](https://github.com/liatrio-labs/claude-code-gauntlet/pull/100),
  [`93ed5bb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/93ed5bbe3a6e98819ec095b95d3474079a3546a0))

### Testing

- **rules**: Pin the instruction budgets as ratchets, and drop one unjustified rule
  ([#100](https://github.com/liatrio-labs/claude-code-gauntlet/pull/100),
  [`93ed5bb`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/93ed5bbe3a6e98819ec095b95d3474079a3546a0))


## v3.3.3 (2026-07-30)

### Bug Fixes

- **agents**: Drop the v2 emission contract the directory rules re-taught
  ([#99](https://github.com/liatrio-labs/claude-code-gauntlet/pull/99),
  [`fe52e75`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fe52e758c6854e2b80289b32b18602ef59626231))

- **rules**: Apply the total-byte budget after dedup, not before it
  ([#99](https://github.com/liatrio-labs/claude-code-gauntlet/pull/99),
  [`fe52e75`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fe52e758c6854e2b80289b32b18602ef59626231))

- **rules**: Deliver directory rules as generated twins, not pointers
  ([#99](https://github.com/liatrio-labs/claude-code-gauntlet/pull/99),
  [`fe52e75`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fe52e758c6854e2b80289b32b18602ef59626231))

- **rules**: Remove claims about code that is not on main, and guard the class
  ([#99](https://github.com/liatrio-labs/claude-code-gauntlet/pull/99),
  [`fe52e75`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fe52e758c6854e2b80289b32b18602ef59626231))

### Documentation

- Make AGENTS.md canonical and give every tool one source
  ([#99](https://github.com/liatrio-labs/claude-code-gauntlet/pull/99),
  [`fe52e75`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fe52e758c6854e2b80289b32b18602ef59626231))


## v3.3.2 (2026-07-30)

### Bug Fixes

- **persist**: Stop the wire from carrying backslash runs the writer cannot transcribe
  ([#92](https://github.com/liatrio-labs/claude-code-gauntlet/pull/92),
  [`1bd722b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/1bd722b2c853037b910e9f99a2fef78ed6569761))


## v3.3.1 (2026-07-29)

### Bug Fixes

- **verify**: Address PR #83 review — exact id keying, line pin, NaN cleanup
  ([#83](https://github.com/liatrio-labs/claude-code-gauntlet/pull/83),
  [`2c219f4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2c219f44e5f094bd5fbd9a5e53c6c04d47d5fd89))

- **verify**: Echo a per-id delta with a content proof, not the findings (#25 PR2)
  ([#83](https://github.com/liatrio-labs/claude-code-gauntlet/pull/83),
  [`2c219f4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2c219f44e5f094bd5fbd9a5e53c6c04d47d5fd89))

- **verify**: Make a malformed slice input diagnosable, and normalise fractional numerics at the
  input boundary ([#83](https://github.com/liatrio-labs/claude-code-gauntlet/pull/83),
  [`2c219f4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2c219f44e5f094bd5fbd9a5e53c6c04d47d5fd89))

- **verify**: Match finding ids exactly, not trimmed
  ([#83](https://github.com/liatrio-labs/claude-code-gauntlet/pull/83),
  [`2c219f4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2c219f44e5f094bd5fbd9a5e53c6c04d47d5fd89))

### Documentation

- **executor**: The executor may have read the arrays, it just must not return them
  ([#83](https://github.com/liatrio-labs/claude-code-gauntlet/pull/83),
  [`2c219f4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2c219f44e5f094bd5fbd9a5e53c6c04d47d5fd89))

- **verify**: Name joinVerifyDeltas' precondition and its only failure mode
  ([#83](https://github.com/liatrio-labs/claude-code-gauntlet/pull/83),
  [`2c219f4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/2c219f44e5f094bd5fbd9a5e53c6c04d47d5fd89))


## v3.3.0 (2026-07-29)

### Bug Fixes

- **collect_project_rules**: Address PR79 parser/security issues
  ([#79](https://github.com/liatrio-labs/claude-code-gauntlet/pull/79),
  [`5ce6bfa`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5ce6bfa2c4991ef0fd82880a492c79ee594207a6))

- **context**: Make the walk bound a tunable runaway guard, not a policy cap
  ([#79](https://github.com/liatrio-labs/claude-code-gauntlet/pull/79),
  [`5ce6bfa`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5ce6bfa2c4991ef0fd82880a492c79ee594207a6))

- **context**: Restore the walk bound and disclose non-markdown pointers
  ([#79](https://github.com/liatrio-labs/claude-code-gauntlet/pull/79),
  [`5ce6bfa`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5ce6bfa2c4991ef0fd82880a492c79ee594207a6))

### Documentation

- **context**: Fix duplication and agent policy
  ([#79](https://github.com/liatrio-labs/claude-code-gauntlet/pull/79),
  [`5ce6bfa`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5ce6bfa2c4991ef0fd82880a492c79ee594207a6))

### Features

- **context**: Resolve @import pointers so project rules actually reach agents
  ([#79](https://github.com/liatrio-labs/claude-code-gauntlet/pull/79),
  [`5ce6bfa`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5ce6bfa2c4991ef0fd82880a492c79ee594207a6))

- **context**: Resolve @import pointers so project rules actually reach agents (#49)
  ([#79](https://github.com/liatrio-labs/claude-code-gauntlet/pull/79),
  [`5ce6bfa`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5ce6bfa2c4991ef0fd82880a492c79ee594207a6))


## v3.2.7 (2026-07-29)

### Bug Fixes

- **wait**: Address PR #77 review comments on awaiter error paths
  ([#77](https://github.com/liatrio-labs/claude-code-gauntlet/pull/77),
  [`15364f7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/15364f77798f0e04508ee1ee9b799a867b68ea39))

- **wait**: Close the /dev/null descriptor on the broken-pipe fallback
  ([#77](https://github.com/liatrio-labs/claude-code-gauntlet/pull/77),
  [`15364f7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/15364f77798f0e04508ee1ee9b799a867b68ea39))

- **wait**: Disclose every scan bound, and degrade a broken pipe
  ([#77](https://github.com/liatrio-labs/claude-code-gauntlet/pull/77),
  [`15364f7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/15364f77798f0e04508ee1ee9b799a867b68ea39))

- **wait**: Harden the awaiter against torn reads, BOMs and early abandonment
  ([#77](https://github.com/liatrio-labs/claude-code-gauntlet/pull/77),
  [`15364f7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/15364f77798f0e04508ee1ee9b799a867b68ea39))

- **wait**: Replace the Phase 3 sleep/Read poll loop with a blocking awaiter
  ([#77](https://github.com/liatrio-labs/claude-code-gauntlet/pull/77),
  [`15364f7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/15364f77798f0e04508ee1ee9b799a867b68ea39))

- **wait**: Replace the Phase 3 sleep/Read poll loop with a blocking awaiter (#26)
  ([#77](https://github.com/liatrio-labs/claude-code-gauntlet/pull/77),
  [`15364f7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/15364f77798f0e04508ee1ee9b799a867b68ea39))

- **wait**: Report the search paths even when no candidate root exists
  ([#77](https://github.com/liatrio-labs/claude-code-gauntlet/pull/77),
  [`15364f7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/15364f77798f0e04508ee1ee9b799a867b68ea39))

- **wait**: Require column-zero document starts in the awaiter scan
  ([#77](https://github.com/liatrio-labs/claude-code-gauntlet/pull/77),
  [`15364f7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/15364f77798f0e04508ee1ee9b799a867b68ea39))

- **wait**: Stop the scan bounds from dropping real results
  ([#77](https://github.com/liatrio-labs/claude-code-gauntlet/pull/77),
  [`15364f7`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/15364f77798f0e04508ee1ee9b799a867b68ea39))


## v3.2.6 (2026-07-28)

### Bug Fixes

- **args**: Address PR #76 review; make CLAUDE.md budget hook CI-safe
  ([#76](https://github.com/liatrio-labs/claude-code-gauntlet/pull/76),
  [`a03a5db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a03a5dbe06bcb2930db8ba6450a16123788ae982))

- **args**: Apply NONCE_RE charset to headShaShort argv safety
  ([#76](https://github.com/liatrio-labs/claude-code-gauntlet/pull/76),
  [`a03a5db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a03a5dbe06bcb2930db8ba6450a16123788ae982))

- **args**: Make entry-guard recovery copy-paste, not inference
  ([#76](https://github.com/liatrio-labs/claude-code-gauntlet/pull/76),
  [`a03a5db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a03a5dbe06bcb2930db8ba6450a16123788ae982))

- **args**: Make entry-guard recovery copy-paste, not inference (#27)
  ([#76](https://github.com/liatrio-labs/claude-code-gauntlet/pull/76),
  [`a03a5db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a03a5dbe06bcb2930db8ba6450a16123788ae982))

### Documentation

- **args**: Name entryArgs in the two seam comments, not the removed helper
  ([#76](https://github.com/liatrio-labs/claude-code-gauntlet/pull/76),
  [`a03a5db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a03a5dbe06bcb2930db8ba6450a16123788ae982))

### Testing

- **docs**: Pin a byte budget on CLAUDE.md so growth cannot be silent
  ([#76](https://github.com/liatrio-labs/claude-code-gauntlet/pull/76),
  [`a03a5db`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/a03a5dbe06bcb2930db8ba6450a16123788ae982))


## v3.2.5 (2026-07-28)

### Bug Fixes

- **verify**: Address PR #71 review comments
  ([#71](https://github.com/liatrio-labs/claude-code-gauntlet/pull/71),
  [`fa5d2a4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa5d2a40f7b102a309924b4e76b63caea25f2c2b))

- **verify**: Degrade only the failed slice, and retry it once first (#54, #25 PR1)
  ([#71](https://github.com/liatrio-labs/claude-code-gauntlet/pull/71),
  [`fa5d2a4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa5d2a40f7b102a309924b4e76b63caea25f2c2b))

### Documentation

- Drop the CLAUDE.md section this change added
  ([#71](https://github.com/liatrio-labs/claude-code-gauntlet/pull/71),
  [`fa5d2a4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa5d2a40f7b102a309924b4e76b63caea25f2c2b))

- **verify**: Correct the stale per-slice dispatch wording the review pass found
  ([#71](https://github.com/liatrio-labs/claude-code-gauntlet/pull/71),
  [`fa5d2a4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa5d2a40f7b102a309924b4e76b63caea25f2c2b))

- **verify**: Name the right detector in the never-drop qualifier
  ([#71](https://github.com/liatrio-labs/claude-code-gauntlet/pull/71),
  [`fa5d2a4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa5d2a40f7b102a309924b4e76b63caea25f2c2b))

- **verify**: Qualify the never-drop claim — trustSlice binds shape, not content
  ([#71](https://github.com/liatrio-labs/claude-code-gauntlet/pull/71),
  [`fa5d2a4`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/fa5d2a40f7b102a309924b4e76b63caea25f2c2b))


## v3.2.4 (2026-07-28)

### Bug Fixes

- **schema**: Address PR #61 review comments and markdownlint
  ([#61](https://github.com/liatrio-labs/claude-code-gauntlet/pull/61),
  [`40a1992`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/40a1992b91a632c2cd35232e8e72630f50db5c0e))

- **schema**: Declare the finding fields the agent contracts already instruct
  ([#61](https://github.com/liatrio-labs/claude-code-gauntlet/pull/61),
  [`40a1992`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/40a1992b91a632c2cd35232e8e72630f50db5c0e))

- **schema**: Declare the finding fields the agent contracts already instruct (#47)
  ([#61](https://github.com/liatrio-labs/claude-code-gauntlet/pull/61),
  [`40a1992`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/40a1992b91a632c2cd35232e8e72630f50db5c0e))

### Chores

- **lint**: Clear CHANGELOG consecutive blank line from 3.2.3 release
  ([#61](https://github.com/liatrio-labs/claude-code-gauntlet/pull/61),
  [`40a1992`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/40a1992b91a632c2cd35232e8e72630f50db5c0e))

- **lint**: Exclude generated CHANGELOG.md from markdownlint
  ([#61](https://github.com/liatrio-labs/claude-code-gauntlet/pull/61),
  [`40a1992`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/40a1992b91a632c2cd35232e8e72630f50db5c0e))

### Documentation

- **bench**: Record the functional-smoke non-change failure floor
  ([#61](https://github.com/liatrio-labs/claude-code-gauntlet/pull/61),
  [`40a1992`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/40a1992b91a632c2cd35232e8e72630f50db5c0e))


## v3.2.3 (2026-07-28)

### Bug Fixes

- **context**: Compute the shared-context read plan instead of asking agents to paginate
  ([#59](https://github.com/liatrio-labs/claude-code-gauntlet/pull/59),
  [`5106d06`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5106d06aecbb6e684f0e5bcccb324fc5460d311f))

- **context**: Compute the shared-context read plan instead of asking agents to paginate (#48)
  ([#59](https://github.com/liatrio-labs/claude-code-gauntlet/pull/59),
  [`5106d06`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5106d06aecbb6e684f0e5bcccb324fc5460d311f))

- **context**: Disclose unplannable read-plan degradation
  ([#59](https://github.com/liatrio-labs/claude-code-gauntlet/pull/59),
  [`5106d06`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5106d06aecbb6e684f0e5bcccb324fc5460d311f))

### Chores

- Drop a stray blank line semantic-release left in CHANGELOG.md
  ([#59](https://github.com/liatrio-labs/claude-code-gauntlet/pull/59),
  [`5106d06`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5106d06aecbb6e684f0e5bcccb324fc5460d311f))

### Refactoring

- **context**: Remove the hand-roll capability instead of guarding it
  ([#59](https://github.com/liatrio-labs/claude-code-gauntlet/pull/59),
  [`5106d06`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/5106d06aecbb6e684f0e5bcccb324fc5460d311f))

## v3.2.2 (2026-07-28)

### Bug Fixes

- **bench**: Address PR #56 review nits on G3 degrade scan
  ([#56](https://github.com/liatrio-labs/claude-code-gauntlet/pull/56),
  [`263614e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/263614eaea39ff720717de1344034b9df1e9478a))

- **bench**: Decide G3 writer degrades from parsed gaps, not raw bytes
  ([#56](https://github.com/liatrio-labs/claude-code-gauntlet/pull/56),
  [`263614e`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/263614eaea39ff720717de1344034b9df1e9478a))

- **lint**: Address code-quality bot findings on PR #51
  ([#51](https://github.com/liatrio-labs/claude-code-gauntlet/pull/51),
  [`348901a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/348901a1e59d72dcb1ee79cb0c3ac8c7c6bca9b6))

- **lint**: Remove double-blank-line markdownlint violation in CHANGELOG.md
  ([#51](https://github.com/liatrio-labs/claude-code-gauntlet/pull/51),
  [`348901a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/348901a1e59d72dcb1ee79cb0c3ac8c7c6bca9b6))

- **lint**: Resolve markdownlint MD038 trailing-space-in-code-span failure, address remaining review
  nits ([#51](https://github.com/liatrio-labs/claude-code-gauntlet/pull/51),
  [`348901a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/348901a1e59d72dcb1ee79cb0c3ac8c7c6bca9b6))

- **persist**: Unwrap JSON-wrapped reports and retry a refused derived persist once
  ([#51](https://github.com/liatrio-labs/claude-code-gauntlet/pull/51),
  [`348901a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/348901a1e59d72dcb1ee79cb0c3ac8c7c6bca9b6))

### Performance Improvements

- Cut review wall-clock without changing review output
  ([#51](https://github.com/liatrio-labs/claude-code-gauntlet/pull/51),
  [`348901a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/348901a1e59d72dcb1ee79cb0c3ac8c7c6bca9b6))

- Cut review wall-clock without changing review output (#38)
  ([#51](https://github.com/liatrio-labs/claude-code-gauntlet/pull/51),
  [`348901a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/348901a1e59d72dcb1ee79cb0c3ac8c7c6bca9b6))

## v3.2.1 (2026-07-27)

### Bug Fixes

- **detection**: Address adversarial audit findings
  ([#45](https://github.com/liatrio-labs/claude-code-gauntlet/pull/45),
  [`00b8164`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00b8164bd6a6ef6e987fdc7db96d7cd3a008d8d3))

- **detection**: Address CodeQL findings on PR #45
  ([#45](https://github.com/liatrio-labs/claude-code-gauntlet/pull/45),
  [`00b8164`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00b8164bd6a6ef6e987fdc7db96d7cd3a008d8d3))

- **detection**: Address round-2 audit findings
  ([#45](https://github.com/liatrio-labs/claude-code-gauntlet/pull/45),
  [`00b8164`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00b8164bd6a6ef6e987fdc7db96d7cd3a008d8d3))

- **detection**: Address round-3 audit findings
  ([#45](https://github.com/liatrio-labs/claude-code-gauntlet/pull/45),
  [`00b8164`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00b8164bd6a6ef6e987fdc7db96d7cd3a008d8d3))

- **detection**: Address round-4 audit findings and pin every fix
  ([#45](https://github.com/liatrio-labs/claude-code-gauntlet/pull/45),
  [`00b8164`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00b8164bd6a6ef6e987fdc7db96d7cd3a008d8d3))

- **detection**: Address round-5 review findings on PR #45
  ([#45](https://github.com/liatrio-labs/claude-code-gauntlet/pull/45),
  [`00b8164`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00b8164bd6a6ef6e987fdc7db96d7cd3a008d8d3))

- **detection**: Make prior-review detection read the signal the pipeline actually writes
  ([#45](https://github.com/liatrio-labs/claude-code-gauntlet/pull/45),
  [`00b8164`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00b8164bd6a6ef6e987fdc7db96d7cd3a008d8d3))

- **detection**: Reapply defect fixes and regenerate bench fixtures
  ([#45](https://github.com/liatrio-labs/claude-code-gauntlet/pull/45),
  [`00b8164`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00b8164bd6a6ef6e987fdc7db96d7cd3a008d8d3))

- **skill**: Surface the previously-reviewed gate in SKILL.md Phase 2
  ([#45](https://github.com/liatrio-labs/claude-code-gauntlet/pull/45),
  [`00b8164`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00b8164bd6a6ef6e987fdc7db96d7cd3a008d8d3))

### Chores

- Apply markdownlint fix to CHANGELOG.md
  ([#45](https://github.com/liatrio-labs/claude-code-gauntlet/pull/45),
  [`00b8164`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/00b8164bd6a6ef6e987fdc7db96d7cd3a008d8d3))

## v3.2.0 (2026-07-27)

### Bug Fixes

- **bench**: Add child-auth {api,subscription} for review children
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Address PR #44 review comments on identity G4
  ([#44](https://github.com/liatrio-labs/claude-code-gauntlet/pull/44),
  [`8b23eab`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b23eabf468a2aee1c4d9401cf58d9032c357910))

- **bench**: Branch child credentialing on an explicit auth mode
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Drop a non-billable cost from the release-card leg too
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Harden identity parse and relative scriptPath match
  ([#44](https://github.com/liatrio-labs/claude-code-gauntlet/pull/44),
  [`8b23eab`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b23eabf468a2aee1c4d9401cf58d9032c357910))

- **bench**: Keep credential-named identifiers out of printed messages
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Name the helper lookup for the file paths it returns
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Never mix credentials across one run dir on resume
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Persist the auth mode a resume of an orphan run dir spends
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Resolve the resume auth mode from one read, not the caller's copy
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Widen the apiKeyHelper preflight to the home-relative .claude dir
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

### Chores

- Apply markdownlint fix to CHANGELOG.md
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- Keep agent SDD scratch out of the tree
  ([#44](https://github.com/liatrio-labs/claude-code-gauntlet/pull/44),
  [`8b23eab`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b23eabf468a2aee1c4d9401cf58d9032c357910))

- Re-apply the markdownlint fix to CHANGELOG.md
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

### Code Style

- **bench**: Lead the subscription prereq comment with its functional reason
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

### Documentation

- Warn against the skip-ci token in commit messages
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Document the subscription child-auth mode
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Log the deferred usage-limit classification in the watch ledger
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Qualify quoted costs and the subscription smoke recommendation
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Record why the per-run knobs are absent from --check's guard
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **skill**: Add pipeline_version and plugin_root to headless echo
  ([#44](https://github.com/liatrio-labs/claude-code-gauntlet/pull/44),
  [`8b23eab`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b23eabf468a2aee1c4d9401cf58d9032c357910))

### Features

- **bench**: Add --child-auth {api,subscription} to the runner
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Environment purity receipts for wrong-plugin rejection
  ([#44](https://github.com/liatrio-labs/claude-code-gauntlet/pull/44),
  [`8b23eab`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b23eabf468a2aee1c4d9401cf58d9032c357910))

- **bench**: Invalidate child runs on plugin identity mismatch
  ([#44](https://github.com/liatrio-labs/claude-code-gauntlet/pull/44),
  [`8b23eab`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b23eabf468a2aee1c4d9401cf58d9032c357910))

- **bench**: Label ledger rows with auth_mode and gate billable cost on it
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Parse pipeline_version and plugin_root identity receipts
  ([#44](https://github.com/liatrio-labs/claude-code-gauntlet/pull/44),
  [`8b23eab`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b23eabf468a2aee1c4d9401cf58d9032c357910))

- **bench**: Prefer echo identity receipts in smoke checker G4
  ([#44](https://github.com/liatrio-labs/claude-code-gauntlet/pull/44),
  [`8b23eab`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b23eabf468a2aee1c4d9401cf58d9032c357910))

### Refactoring

- **bench**: Give the child-auth vocabulary and manifest chain one home
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

### Testing

- **bench**: Assert the CHILD process never receives the metered key
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Cover G4 defense-in-depth echo plus stale scriptPath
  ([#44](https://github.com/liatrio-labs/claude-code-gauntlet/pull/44),
  [`8b23eab`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8b23eabf468a2aee1c4d9401cf58d9032c357910))

- **bench**: Drop an unused module import from test_ledger
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

- **bench**: Exercise report.py's sys.path shim through a real script run
  ([#40](https://github.com/liatrio-labs/claude-code-gauntlet/pull/40),
  [`8c23613`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8c23613107d2e6cf3c5dbf193ee81b74df2585cf))

## v3.1.3 (2026-07-24)

### Bug Fixes

- Repair the tier-slug contradiction and the workflow's dead remediation step
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

- **ci**: Make the label helper refuse unusable input and close test gaps
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

### Chores

- Apply markdownlint autofix to CHANGELOG.md
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

### Continuous Integration

- Verify the label manifest against the repository's labels
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

### Documentation

- Add SECURITY.md and put it in the cspell scope
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

- Align CONTRIBUTING and the PR checklist with the CI-enforced gates
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

- Check in the label taxonomy and expand the work-queue standard
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

- Cut unauthorized policy from SECURITY.md and fix stale claims
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

- Drop the invented tier slug and finish the conduct-channel split
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

- Record two verification gotchas in AGENTS.md
  ([`4db589a`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/4db589ab9f1561c52dfd8b470577c23a54aca871))

- Refresh the public contribution surface for v3
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

- Resolve the label taxonomy and tier vocabulary against their sources
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

- Sync issue forms with the shipped v3 architecture
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

### Testing

- Address code-gauntlet review findings on PR #41
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

- Harden the contribution-surface contract after adversarial review
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

- Pin the public contribution surface (Issue #30)
  ([`ad15f2f`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/ad15f2fc13225b6addbf287d4267dd117a1e6d44))

## v3.1.2 (2026-07-24)

### Bug Fixes

- **bench**: Catch writer degrade on compact-return carriers
  ([`66f6648`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66f6648d83ed9056f0f98cb0f66b0cd444570441))

- **bench**: Codify measurement policy with mini subset and smoke checker
  ([`66f6648`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66f6648d83ed9056f0f98cb0f66b0cd444570441))

- **bench**: Cover GitLab/union-schema paths and align mini dashboard bits
  ([`66f6648`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66f6648d83ed9056f0f98cb0f66b0cd444570441))

- **bench**: Cover wf collect wiring and grade --tier mini in report
  ([`66f6648`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66f6648d83ed9056f0f98cb0f66b0cd444570441))

- **bench**: Ignore nested verify scriptPath in smoke G4
  ([`66f6648`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66f6648d83ed9056f0f98cb0f66b0cd444570441))

- **bench**: Point smoke checker at real workflow records
  ([`66f6648`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66f6648d83ed9056f0f98cb0f66b0cd444570441))

- **bench**: Stop incomplete mirror caches from poisoning CI
  ([`66f6648`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66f6648d83ed9056f0f98cb0f66b0cd444570441))

### Chores

- Apply markdownlint-cli2 autofix to CHANGELOG.md
  ([`66f6648`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/66f6648d83ed9056f0f98cb0f66b0cd444570441))

## v3.1.1 (2026-07-23)

### Bug Fixes

- Apply markdownlint fix to CHANGELOG blank lines
  ([`bcd543b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/bcd543b4b131b0b4ada93260b2c43aa995b767f9))

### Documentation

- Add AGENTS.md with Cursor Cloud dev environment setup
  ([`bcd543b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/bcd543b4b131b0b4ada93260b2c43aa995b767f9))

- Add AGENTS.md with Cursor Cloud setup instructions
  ([`bcd543b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/bcd543b4b131b0b4ada93260b2c43aa995b767f9))

- Clarify markdownlint-fix CHANGELOG gotcha in AGENTS.md
  ([`bcd543b`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/bcd543b4b131b0b4ada93260b2c43aa995b767f9))

## v3.1.0 (2026-07-23)

### Bug Fixes

- **agents**: Schema-declared extras are omit-not-null; changelog markdownlint fix (Bugbot PR-20
  wave 1)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **args,docs**: Shape-guard exclusionPatterns like reviewConfig.ignore; correct stale post-c8 doc
  claims (adversarial review)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **guard**: Mirror stage defaults for absent size limits — agent-count guard can never go
  NaN-silent (#17 item 8)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **skill**: AgentFlags is a derivation rule at assembly time + pre-dispatch light-scope check (M4
  live miss)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **skill**: Ground the light-scope answer in a fresh env re-read at assembly (M4 second miss)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **summarize**: Pin changedLines in the bucketed-path merge prompt too (Bugbot PR-20 wave 2)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

### Chores

- **bench**: Ledger + report for M3 union smoke (smoke-20260723-033811-6ea1737)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **bench**: Ledger + report for M3-of-record smoke-20260723-051739-1c6a310
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **bench**: Ledger + report for mini-subset A (custom-20260723-070640-c1dd46f, FAILED paired bar ->
  item-4 surgical revert)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **bench**: Ledger + report for mini-subset A re-run (custom-20260723-102149-381e9ff) — V3.1
  comparison row
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

### Documentation

- Qualify anchor noise-rate comparability in benchmark results
  ([#18](https://github.com/liatrio-labs/claude-code-gauntlet/pull/18),
  [`9090838`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/9090838301f974bbeadb8fdd4b62b0fdb6db29ab))

- **bench**: Reframe the report as a release-progression artifact; README results as v2 -> v3.0 ->
  v3.1
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **delivery**: Let-me-pick deselections apply to the prIdentity wrapper path too (Bugbot PR-20)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **readme**: Add the v3.1 paired mini-subset row to the benchmark table
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

### Features

- Code-gauntlet v3.1 benchmark-gated hardening + orchestrator-model pinning
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **agents**: Remove v2 NDJSON emission contract from discovery agents — v3 by-value output is the
  sole path (live-run L10)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **args**: Validation mirrors consumption — require changedFiles/changedLines, demote
  changedFilesPath to optional provenance (#17 item 6)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **challenge**: Structured blind location (file/line) replaces dead code field; prompt return-shape
  matches schema (#17 item 1 + wave-3 rider)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **hardening**: Waist validation for reviewConfig, entry-args guard, PR-identity delivery wrapper,
  legacy REVIEW.md self-heal, info/exclude, failingPhase (live-run L1-L9)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **policy**: Pin explicit full model IDs through resolvePolicy — agent pins immune to orchestrator
  session variant (#17 V3.1)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **scope**: Wire light scope — deep flag gates the seven non-core dimensions, full scope
  byte-identical (#17 item 7)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

- **verify**: Echo content-fidelity gate, numeric confidence end-to-end, deterministic agent/extras
  echo, writer write-proof (#17 items 2,3,4,5)
  ([`08da653`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/08da6532142a624197cd4c3e4612d2b140eb5140))

## v3.0.0 (2026-07-23)

### Bug Fixes

- **adjudicator**: Recover verdict replies with unescaped inner quotes [owner-approved]
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Child-model default back to inherit — both sonnet variants measured worse
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Classify killed-background workflow distinctly (not config_echo_mismatch)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Invoke namespace-qualified /deep-review:deep-review
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Uncap CLI background-wait ceiling so long Workflows aren't killed
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **build**: Strip duplicate trailing newline in generated bundle
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **parity**: CRLF bug in loadExclusions bullet-list fallback + review nits
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **parity**: PyIntStrict accepts booleans, matching Python int(bool)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **pipeline**: Apply the agent-count guard — wire coarsenLimits into runWith (Bugbot)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **pipeline**: Guard counts absent challengeCap as challenge-all, matching the stage (Bugbot)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **pipeline**: Land Bugbot #1 (validate content) and #3 (agent short-name)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **pipeline**: Land final-review findings — pin numerics on UNVERIFIED path, extract modelFor
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **release**: Bump PIPELINE_VERSION at its source, not just the bundle
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **release**: Remove unused meta.version instead of patching its drift
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **v3**: Preserve finding description through verify; exempt dashboard from mutation guard
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **v3**: Repair five smoke-revealed runtime defects + runner integrity guard
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Align every dispatch to the platform agent()/parallel() contract
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Args-waist rename contract comments + 3 tests
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Correct entry contract per live Workflow-tool probe
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Make discover degradation reachable (null agent -> dims degraded)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Materialize verify slice inputs; resume state on failure paths
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Normalize agent field names in validate/challenge stages
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Persist v2 aliases, checkpoint round-trip, report segmentation
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

### Chores

- Fix pre-commit formatting (markdownlint, end-of-file-fixer)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: BUILD_GATE — fresh bundle, all suites green
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

### Continuous Integration

- Fix semantic-release OIDC subject after repo rename
  ([#19](https://github.com/liatrio-labs/claude-code-gauntlet/pull/19),
  [`8893dcd`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/8893dcd8b65839f1a0dd11062a51c31b2a1e4d7c))

### Documentation

- Add Phase 3 workflow wait protocol to SKILL (poll to terminal before Phase 8)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- Fix markdownlint failures blocking merge
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- Full README pass for the v3 launch + CI job for the JS suite
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- Reconcile SKILL v3 prose to workflow behavior (triage descriptive, resume state, phase refs)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- SKILL.md v3 workflow invocation + CLAUDE.md JS rules
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **artifact-writer**: Document postReview in the final-artifacts payload shape
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Addendum — workflow entry contract pinned during build
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Draft provisional D2 pending owner confirmation
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Finalize Phase 0 gate — decisions D1-D3 recorded
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Online validation addendum for build/bench discoveries
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Record agent() failure-contract and queueing probes (tests 5, 10)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Record headless executor permission matrix (test 4, five legs)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Record model/effort routing probes and D3 (tests 6, 7, 16)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Record semantic-release lockstep probe (test 14)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Record size-limit and owner-gated probe results (tests 8, 9, 11, 12, 15)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Record unattended executor-permission data point (test 4 partial)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Record workflow invocation probe results (tests 1-3, 13)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **research**: Scaffold v3 Phase 0 smoke-test findings artifact
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **skill**: Include top-level checkpoints in the compact-return shape
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **skill**: Mark light/trivial scope as unwired in v3.0 (Bugbot)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

### Features

- Code-gauntlet v3 (formerly deep-review) — workflow-native pipeline
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- Rename plugin to code-gauntlet (formerly deep-review)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Add --prs explicit golden-PR list override
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Add v2-vs-v3 verdict panel + normalized efficiency
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Allow 1m-context child-model variants
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Bring every dashboard section current with the full ledger
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Expose holdout tier in run.py CLI
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Make the report dashboard legible to share
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Pin child-session model per tool (Gate-2 config)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **bench**: Wire deep-review-v3 into the frozen bench harness
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **v3**: Calibrate discoverPrompt against agent self-censoring (hill-climb iter 2)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **v3**: Deliver all challenge-survivors, deterministic Phase 8 selection (hill-climb iter 4)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **v3**: Delivery tier as a user choice, default all (hill-climb iter 4, refined)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **v3**: Enrich discovery dispatch prompt to v2-grade elicitation
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **v3**: Iter-5 quality — non-security threshold 55, challenge teeth, discovery sweeps
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **v3**: Scope calibration paragraph to bug-detector only (hill-climb iter 3)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **v3**: ValidateArgs accepts optional delivery selector (iter 4 delta)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **verify**: Receipt + executor agent + UNVERIFIED degradation path
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Args waist + argsVersion validation
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Bundle build system, entry contract, and version_variables
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: DIMENSIONS registry + S5 policy resolver
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Report/writer/checkpoints, top-level orchestration, boundary parity
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Stages 1-3 (summarize/discover/merge) with degradation + agent-count coarsening
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **workflows**: Validate/filter/challenge stages with degradation semantics
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

### Performance Improvements

- **pipeline**: Gate-2 overhead-only token cuts (validate batch, slim checkpoint, writer dedup)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

### Refactoring

- **policy**: Remove the frontier mode — ship the single benchmarked policy
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

### Testing

- **bench**: Resume honors manifest tool over CLI default
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **parity**: ApplyChallenges twin (comparator/deep-clone/dedup reuse)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **parity**: ApplyValidations twin (int-strictness trap)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **parity**: Dual-runtime parity harness + findingDedup twin
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **parity**: FilterFindings twin part 1 (thresholds/injection/exclusions)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **parity**: FilterFindings twin part 2 (disagreement/dedup_cross_agent, pyRound)
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **parity**: MergeFindings twin
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

- **parity**: Scanner edge fixtures + divergence notes
  ([#16](https://github.com/liatrio-labs/claude-code-gauntlet/pull/16),
  [`cdf19f8`](https://github.com/liatrio-labs/claude-code-gauntlet/commit/cdf19f81f6ca04c6f1bedf2d85deff0a8f4a02c9))

## v2.6.0 (2026-07-18)

### Bug Fixes

- **bench**: Actionable score_run failure surface, naive-anchor costs, nested payload probe
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Adjudicator retries non-object JSON; string line normalized before hunk slicing
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Collision-proof per-PR dirs, judge-pin fallback, naive reason and shape validation
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Contain OSError and cleanup failures per-PR; smoke workflow gets actions:write for
  artifact upload ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Exclude capacity fields from token usage sums
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Failed-run reason names is_error, not the envelope subtype
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Fetcher pins merge-base as base_sha; anchor adjudicator iterates candidate records
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Forward gh auth into the isolated context; single canonical envelope parser
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Harden run loop against missing-SHA sentinels and clone failures; nonzero exit on
  failed runs ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Load metered key from bench/.env into the claude invocation env
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Naive-anchor structured output contract wired through the adapter
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Per-PR containment of unexpected errors; per-candidate adjudication identity
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Pre-clean stale scorer stage outputs; calibrate watchdog to 45m
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Re-pin 4 base SHAs to mirror merge-base (API base.sha was branch tip, not branch point)
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Self-heal stale worktrees on resume; naive invocation labeling; single dotenv parser
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Single canonical dotenv reader for prereqs and build_env
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Wire --score-only to score_run
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **headless**: Config-echo receipt must reach the final message and report; invoke accepts all
  three sources ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **headless**: Dry-run stdout reports capture, not posting
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **headless**: Env-enforced dry-run in post_review; robust naive fence parse; shared scorer stage
  runner ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **headless**: Review closed/merged PRs, never checkout live heads; fix stale payload_path
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

### Code Style

- Pre-commit fixes; exclude bench/golden fixtures from markdownlint; JSON writers emit trailing
  newline ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

### Continuous Integration

- Bench self-tests on PR; live smoke via workflow_dispatch
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- Pin publish-to-marketplace reusable workflow to @main
  ([#13](https://github.com/liatrio-labs/claude-deep-review/pull/13),
  [`53cd5be`](https://github.com/liatrio-labs/claude-deep-review/commit/53cd5be1ff4a0465c13029fd92f6800ad6efb591))

- Restore last-known-good publish-to-marketplace pin for diagnosis
  ([#14](https://github.com/liatrio-labs/claude-deep-review/pull/14),
  [`8ecd975`](https://github.com/liatrio-labs/claude-deep-review/commit/8ecd975dfa964082d6c3e2a3a20f9de6ef0ea24c))

- Trigger marketplace publish on release and workflow_dispatch
  ([#12](https://github.com/liatrio-labs/claude-deep-review/pull/12),
  [`c2ee576`](https://github.com/liatrio-labs/claude-deep-review/commit/c2ee576cf4de887747ccb78b939f2d771fa7bd17))

### Documentation

- **bench**: Stranger quickstart README
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **research**: P1 bypass probe completed — all three modes confirmed
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **research**: Record harness headless probes (artifact 33)
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

### Features

- Bench harness + headless review mode (v3 pre-work)
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Anchors re-judged under pinned judge
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Committed performance dashboard (report.py generates report.html from the ledger)
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Fetch-and-pin per-PR head/base SHAs
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Freeze baselines and protected-path SHAs
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Headless invoker with watchdog, invalid-run detection, cost capture
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Mirror+worktree lifecycle with SHA drift guard
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: One-command runner ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Payload-to-candidates adapter
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Pin judge to claude-opus-4-8 alias (no dated 4.8 exists; discrepancy logged)
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: PR-granular checkpointing and append-only ledger
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Re-pin judge to claude-opus-4-5-20251101 (4.8 rejects temperature; spec H5 jointly
  unsatisfiable) ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Record k=5 judge determinism (judge_sd = 0)
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Record smoke, naive-anchor, and v2 baseline ledger rows
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Scaffold bench/ and env template
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Scoring orchestration, frozen adjudicator, judge pin
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Sign delta_noise=0.24; final protected-path freeze
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Vendor anchor candidates + judge plumbing spot-check
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Vendor golden data and pinned subsets
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Vendor pinned scorer (dedup+judge) with attribution
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **headless**: Add --dry-run payload capture to post_review.py
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **headless**: DEEP_REVIEW_HEADLESS env contract + gate carve-outs
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

### Testing

- **bench**: Fix module reference in capacity-field test
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

- **bench**: Local headless E2E fixture
  ([#15](https://github.com/liatrio-labs/claude-deep-review/pull/15),
  [`fa8aa35`](https://github.com/liatrio-labs/claude-deep-review/commit/fa8aa353d1df40ce027158ee705d6357d8c22e7d))

## v2.5.0 (2026-07-16)

### Bug Fixes

- Address CodeRabbit review nitpicks
  ([#5](https://github.com/liatrio-labs/claude-deep-review/pull/5),
  [`9c2ca28`](https://github.com/liatrio-labs/claude-deep-review/commit/9c2ca2831b5217be247adc48f487eb6e9758266b))

- Address PR #5 review loose ends (dropped_no_id, dedup test, docs)
  ([#8](https://github.com/liatrio-labs/claude-deep-review/pull/8),
  [`8efe604`](https://github.com/liatrio-labs/claude-deep-review/commit/8efe60432bea276c26f2a0f11e00c274667ca897))

- Address review feedback on finding dedup module
  ([#5](https://github.com/liatrio-labs/claude-deep-review/pull/5),
  [`9c2ca28`](https://github.com/liatrio-labs/claude-deep-review/commit/9c2ca2831b5217be247adc48f487eb6e9758266b))

- Give change-summarizer a non-empty tools list for Claude Code 2.1.211+
  ([#10](https://github.com/liatrio-labs/claude-deep-review/pull/10),
  [`4976fa0`](https://github.com/liatrio-labs/claude-deep-review/commit/4976fa04aa1cdd67459e4129268ea4b2c8f7f607))

- Resolve 3 blocking issues from leehopper review
  ([#5](https://github.com/liatrio-labs/claude-deep-review/pull/5),
  [`9c2ca28`](https://github.com/liatrio-labs/claude-deep-review/commit/9c2ca2831b5217be247adc48f487eb6e9758266b))

- **merge_findings**: Count dropped_no_id from pre-validation findings
  ([#8](https://github.com/liatrio-labs/claude-deep-review/pull/8),
  [`8efe604`](https://github.com/liatrio-labs/claude-deep-review/commit/8efe60432bea276c26f2a0f11e00c274667ca897))

- **merge_findings**: Ensure scripts/ on sys.path for direct invocation
  ([#5](https://github.com/liatrio-labs/claude-deep-review/pull/5),
  [`9c2ca28`](https://github.com/liatrio-labs/claude-deep-review/commit/9c2ca2831b5217be247adc48f487eb6e9758266b))

### Chores

- Strip trailing whitespace in finding_dedup.py
  ([#5](https://github.com/liatrio-labs/claude-deep-review/pull/5),
  [`9c2ca28`](https://github.com/liatrio-labs/claude-deep-review/commit/9c2ca2831b5217be247adc48f487eb6e9758266b))

### Continuous Integration

- Bump publish-to-marketplace workflow SHA to 933e23c
  ([`bbeb92b`](https://github.com/liatrio-labs/claude-deep-review/commit/bbeb92bf54bdd1e237c56b61059cfb88afa5a1fc))

- Publish to marketplace after semantic release
  ([`4761e94`](https://github.com/liatrio-labs/claude-deep-review/commit/4761e94e50c425a03f28b4e9cf226be5eb1d3440))

- Unblock semantic-release by decoupling marketplace publish
  ([#11](https://github.com/liatrio-labs/claude-deep-review/pull/11),
  [`5f8aa87`](https://github.com/liatrio-labs/claude-deep-review/commit/5f8aa873a4ec6758dd61f1c2407792e149b1a185))

### Documentation

- Add privacy policy
  ([`3b821f5`](https://github.com/liatrio-labs/claude-deep-review/commit/3b821f5f1c8cb714c4864ed5d72a1376094597c4))

- **claude-md**: Add finding_dedup.py to pipeline-script list
  ([#8](https://github.com/liatrio-labs/claude-deep-review/pull/8),
  [`8efe604`](https://github.com/liatrio-labs/claude-deep-review/commit/8efe60432bea276c26f2a0f11e00c274667ca897))

- **finding_dedup**: Show standalone and pytest import forms
  ([#8](https://github.com/liatrio-labs/claude-deep-review/pull/8),
  [`8efe604`](https://github.com/liatrio-labs/claude-deep-review/commit/8efe60432bea276c26f2a0f11e00c274667ca897))

### Features

- Add standalone finding deduplication module with cross-session persistence
  ([#5](https://github.com/liatrio-labs/claude-deep-review/pull/5),
  [`9c2ca28`](https://github.com/liatrio-labs/claude-deep-review/commit/9c2ca2831b5217be247adc48f487eb6e9758266b))

### Refactoring

- Extract dedup_by_id from merge_findings into standalone module
  ([#5](https://github.com/liatrio-labs/claude-deep-review/pull/5),
  [`9c2ca28`](https://github.com/liatrio-labs/claude-deep-review/commit/9c2ca2831b5217be247adc48f487eb6e9758266b))

- Scope PR to dedup_by_id extraction only (route A)
  ([#5](https://github.com/liatrio-labs/claude-deep-review/pull/5),
  [`9c2ca28`](https://github.com/liatrio-labs/claude-deep-review/commit/9c2ca2831b5217be247adc48f487eb6e9758266b))

### Testing

- Avoid hardcoded path in merge_findings import regression
  ([#5](https://github.com/liatrio-labs/claude-deep-review/pull/5),
  [`9c2ca28`](https://github.com/liatrio-labs/claude-deep-review/commit/9c2ca2831b5217be247adc48f487eb6e9758266b))

- **finding_dedup**: Pin first-wins equal-priority collision invariant
  ([#8](https://github.com/liatrio-labs/claude-deep-review/pull/8),
  [`8efe604`](https://github.com/liatrio-labs/claude-deep-review/commit/8efe60432bea276c26f2a0f11e00c274667ca897))
