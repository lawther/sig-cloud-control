# Changelog

## [0.6.2](https://github.com/lawther/sig-cloud-control/compare/v0.6.1...v0.6.2) (2026-12-23)


### Bug Fixes

* stop implying the stored password is protected by encryption ([b1373da](https://github.com/lawther/sig-cloud-control/commit/b1373da1b6cc8616c3b587a36a2189910a78cf8e))

## [0.6.1](https://github.com/lawther/sig-cloud-control/compare/v0.6.0...v0.6.1) (2026-12-23)


### Bug Fixes

* raise APIError when the API rejects a mode command ([44df165](https://github.com/lawther/sig-cloud-control/commit/44df1653f8b9da4c392a75930644ff135b2ae868))

## [0.6.0](https://github.com/lawther/sig-cloud-control/compare/v0.5.3...v0.6.0) (2026-12-22)


### Features

* add command-state to read the running battery command ([ea4374b](https://github.com/lawther/sig-cloud-control/commit/ea4374b6046d206928f4f96ebc3775889b7464e7))
* verify the login during setup before saving the config ([2133888](https://github.com/lawther/sig-cloud-control/commit/213388815902d459d862a69fd8edee0c127720d6))


### Bug Fixes

* report a rejected login as a one-line authentication error ([b862991](https://github.com/lawther/sig-cloud-control/commit/b862991aea9bf92f28e3d02cdf931207bf1576aa))

## [0.5.3](https://github.com/lawther/sig-cloud-control/compare/v0.5.2...v0.5.3) (2026-12-19)


### Bug Fixes

* **release:** derive the version from __init__.py so uv.lock needs no bump ([3197a9f](https://github.com/lawther/sig-cloud-control/commit/3197a9f716a78040c229e2f9f44b8826bf0a6b6e))

## [0.5.2](https://github.com/lawther/sig-cloud-control/compare/v0.5.1...v0.5.2) (2026-12-17)


### Bug Fixes

* **core:** pin fleet-managed files to LF in .gitattributes ([3d49b45](https://github.com/lawther/sig-cloud-control/commit/3d49b45f4d95466cf97998cce24f782ddee20158))
* **deps:** bump the security group across 1 directory with 2 updates ([74b91f1](https://github.com/lawther/sig-cloud-control/commit/74b91f11dd37eef00e8d3d8868673f32bc186487))
* **packaging:** drop Python version classifiers that the floor contradicts ([2a36265](https://github.com/lawther/sig-cloud-control/commit/2a362655c73bbe60cdef466f3e62f9e677188d2d))

## [0.5.1](https://github.com/lawther/sig-cloud-control/compare/v0.5.0...v0.5.1) (2026-10-10)


### Bug Fixes

* **ci:** specify repo when publishing release ([9041d85](https://github.com/lawther/sig-cloud-control/commit/9041d85f5b3c0fc9ce0c387e5d621e12b410d346))

## [0.5.0](https://github.com/lawther/sig-cloud-control/compare/v0.4.0...v0.5.0) (2026-10-10)


### Features

* add version-controlled git hooks and auto-install on precommit ([278275f](https://github.com/lawther/sig-cloud-control/commit/278275f288cd9c3e55c6d30a8046c68fe2fc6c58))


### Bug Fixes

* **lint:** resolve Australian English spelling and external API lints ([f830716](https://github.com/lawther/sig-cloud-control/commit/f8307164e6094e2a2cc94450dd1fe43a9ad624df))
* resolve ML400 unvalidated data lints and update test coverage ([6beb67d](https://github.com/lawther/sig-cloud-control/commit/6beb67ded64db21f47d2138ee790aaee0b24c375))

## [0.4.0](https://github.com/lawther/sig-cloud-control/compare/v0.3.3...v0.4.0) (2026-04-30)


### Features

* upgrade release-please-action to v5 ([e9a4d77](https://github.com/lawther/sig-cloud-control/commit/e9a4d771b939eb3c364dfcf64bf6e6b828119735))

## [0.3.3](https://github.com/lawther/sig-cloud-control/compare/v0.3.2...v0.3.3) (2026-04-30)


### Documentation

* add quickstart guide, power flag explanation, and updated installation instructions to README ([4d6b90b](https://github.com/lawther/sig-cloud-control/commit/4d6b90bbd9bc19f7f0c1bc39e409e46eae072ebd))

## [0.3.2](https://github.com/lawther/sig-cloud-control/compare/v0.3.1...v0.3.2) (2026-04-24)


### Bug Fixes

* **cli:** correct path highlighting in show-config command ([d915a55](https://github.com/lawther/sig-cloud-control/commit/d915a55141b8852aeb6ff9973c4e887d9d05d9f5))

## [0.3.1](https://github.com/lawther/sig-cloud-control/compare/v0.3.0...v0.3.1) (2026-04-22)


### Documentation

* update disclaimer wording and fix spelling in README ([77d4f40](https://github.com/lawther/sig-cloud-control/commit/77d4f4049a505b57ce07bb3b562ad57a4220c782))

## [0.3.0](https://github.com/lawther/sig-cloud-control/compare/v0.2.0...v0.3.0) (2026-04-22)


### Features

* bump package version to 0.2.0 and update Region import in README examples ([ca2c857](https://github.com/lawther/sig-cloud-control/commit/ca2c85766038c0e243c4a0784a066a906341c30b))

## [0.2.0](https://github.com/lawther/sig-cloud-control/compare/v0.1.1...v0.2.0) (2026-04-22)


### Features

* add multi-region support ([94ae05c](https://github.com/lawther/sig-cloud-control/commit/94ae05c83ab159d66989f9a5f16f7f80ce0f1665))
* add show-config command ([e50b785](https://github.com/lawther/sig-cloud-control/commit/e50b78525c6b5f8442023c6910b9b7787124a635))

## [0.1.1](https://github.com/lawther/sig-cloud-control/compare/v0.1.0...v0.1.1) (2026-04-22)


### Bug Fixes

* correct pyproject.toml packaging configuration ([0e62d59](https://github.com/lawther/sig-cloud-control/commit/0e62d59e29ed9f7d534aaf798ea0e6382d26d0fd))

## 0.1.0 (2026-04-21)


### Features

* add Justfile with common development tasks ([7770f57](https://github.com/lawther/sig-cloud-control/commit/7770f5708489f75dc1021035a4f8712a0b449b52))
* add password encryption, internal client constants, and interactive CLI setup ([9c0e694](https://github.com/lawther/sig-cloud-control/commit/9c0e694cc69fd579cdcf53cbf401e4abfc64b2a7))
* add warning when overwriting config file in setup command ([10d2af7](https://github.com/lawther/sig-cloud-control/commit/10d2af70cd8d6d4978b396479d8a9a299d364179))
* **client:** mildly obfuscate hardcoded encryption key and IV ([cb12b38](https://github.com/lawther/sig-cloud-control/commit/cb12b3896448553cc9169da2c789a2f37e951f20))
* **cli:** use tomli-w for config setup and improve station_id caching ([736ce29](https://github.com/lawther/sig-cloud-control/commit/736ce29b6015fcefd43f2af382b750d13166dfd5))
* improve CLI/library UX and documentation ([ad36d9a](https://github.com/lawther/sig-cloud-control/commit/ad36d9a963de4673ce33313190c1944bbbef34d8))
* initial implementation of Sigen Cloud control library and CLI ([6eb01c8](https://github.com/lawther/sig-cloud-control/commit/6eb01c8cb1c4a213fde7f4cb15f1ef05b1b1947e))
* rename library to sig-cloud-control and update client/error names ([06e4e05](https://github.com/lawther/sig-cloud-control/commit/06e4e057d7799eb672bb00fe5f0aaadc42f6f7ca))
* setup automatic pre-commit checks with Justfile as SSOT ([2b72b78](https://github.com/lawther/sig-cloud-control/commit/2b72b78975a5f3a0372b92058aaf515c09fd7dc2))
* setup pypi packaging, apache-2.0 license, and improved cli/library ux ([8ed372c](https://github.com/lawther/sig-cloud-control/commit/8ed372c528b44c51318f88f5c30973c2d8a218ac))


### Bug Fixes

* allow longer passwords ([1706de9](https://github.com/lawther/sig-cloud-control/commit/1706de90427cf0aac6a652f1b879b613b4bd7e1d))
* **client:** await async cache loading and update tests to use AsyncMock ([cbd489f](https://github.com/lawther/sig-cloud-control/commit/cbd489fa6df4f02a495a99bf3b8061bbf278fa4d))
* explicitly pass GITHUB_TOKEN to release-please action ([a4816d0](https://github.com/lawther/sig-cloud-control/commit/a4816d0c6670bbbafca2954f6f4dd90f86cba7c7))
* Insecure Cache File Creation (TOCTOU) in SigCloudClient ([a6d6046](https://github.com/lawther/sig-cloud-control/commit/a6d604692d1ac11b217e8066343c8d0d223bae68))
* migrate to googleapis/release-please-action ([d1c881c](https://github.com/lawther/sig-cloud-control/commit/d1c881c3dbb2bbcf580cc72adb1529e7a6880a46))
* move tomli-w to cli extra and dev group, align release workflow versions ([29dbf87](https://github.com/lawther/sig-cloud-control/commit/29dbf875c7e89eae73df064f60566294f85d15e5))
* refactor Justfile for reliable error reporting and 4-space indentation ([f8e82cd](https://github.com/lawther/sig-cloud-control/commit/f8e82cd489805d4a269cbf83491eaec610b68cfa))
* refactor Justfile recipes for reliable error reporting and add linting ([ec0debc](https://github.com/lawther/sig-cloud-control/commit/ec0debcfc9672a89a841eb38e3e1665362fdba10))
* refactor precommit recipe for reliable error reporting ([8790d23](https://github.com/lawther/sig-cloud-control/commit/8790d23a8fea650d1f4a136abbd8175606451bac))
* resolve type-checking errors and improve pydantic model compatibility ([5c63575](https://github.com/lawther/sig-cloud-control/commit/5c63575637bf1b3a09765408a25d666fc0862490))


### Performance Improvements

* cache Cipher instance in SigCloudClient ([35aa2a8](https://github.com/lawther/sig-cloud-control/commit/35aa2a8686cfbe86ab6ecb379fdc78e10ed6d6ce))
* offload synchronous file I/O to thread pool in SigCloudClient ([#5](https://github.com/lawther/sig-cloud-control/issues/5)) ([0662343](https://github.com/lawther/sig-cloud-control/commit/066234365708ac98b7f900c56c58e0418a50764e))
* optimize token cache loading by removing redundant exists() check ([#8](https://github.com/lawther/sig-cloud-control/issues/8)) ([d24ad8c](https://github.com/lawther/sig-cloud-control/commit/d24ad8c21a1bf294dd114f0fee84ebbad6851a61))


### Documentation

* clarify self-consumption mode description in README ([5c5ef95](https://github.com/lawther/sig-cloud-control/commit/5c5ef952559a6219e016bedacde765dfb7624de1))
* remove obsolete stuff ([fc467c7](https://github.com/lawther/sig-cloud-control/commit/fc467c7c8c0d17de51998a1ce9e12311844d6d5a))
* update warning formatting in README and consolidate linting instructions in GEMINI.md ([cb54cc0](https://github.com/lawther/sig-cloud-control/commit/cb54cc0836725514fb0f1bda9b5fa5f629542b52))
