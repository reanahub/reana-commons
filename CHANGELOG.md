<!-- markdownlint-disable MD013 -->
<!-- markdownlint-disable MD024 -->

# Changelog

## [0.9.12](https://github.com/reanahub/reana-commons/compare/0.9.11...0.9.12) (2026-12-30)


### ⚠ BREAKING CHANGES

* **api:** Remove the token issuance and revocation endpoints from the server API contract. Enable TLS certificate verification by default and require a configured REANA server URL. Stop falling back to the infrastructure service account for runtime pods; configure the runtime service account explicitly where needed. Upgrade the REANA client and cluster together for OIDC; older alpha clients are incompatible with the new API contract. For a legacy 0.95 alpha cluster, pin reana-client==0.95.0a5 and reana-commons==0.95.0a22.

### Build

* **python:** add kubernetes upper version pin ([#578](https://github.com/reanahub/reana-commons/issues/578)) ([39ec762](https://github.com/reanahub/reana-commons/commit/39ec76251ce6f22be022115f6e240598705edbbb))
* **python:** add support for Python 3.14 ([#506](https://github.com/reanahub/reana-commons/issues/506)) ([bbaf884](https://github.com/reanahub/reana-commons/commit/bbaf8847a3b5a3e2ebf78c10f261e72a4d16fcf9))
* **python:** add support for Python 3.15 ([#554](https://github.com/reanahub/reana-commons/issues/554)) ([afee5e0](https://github.com/reanahub/reana-commons/commit/afee5e0e83b24e355934a7aefe1d3d91fdfe34cc))
* **python:** bump kubernetes lower pin to 23.6.0 ([#517](https://github.com/reanahub/reana-commons/issues/517)) ([3ad24e2](https://github.com/reanahub/reana-commons/commit/3ad24e215448a3279c36c5b96ed906347e580acf))
* **python:** declare licence without deprecated classifier ([#606](https://github.com/reanahub/reana-commons/issues/606)) ([3931493](https://github.com/reanahub/reana-commons/commit/393149349c45c5ad1ea8400ef995fd9a52f1bd3f))
* **python:** fix "package would be ignored" warnings ([#608](https://github.com/reanahub/reana-commons/issues/608)) ([336dfd1](https://github.com/reanahub/reana-commons/commit/336dfd1f6b2a717024140d6143d0359aa469222e))
* **python:** pin exact Yadage versions in yadage extra ([#588](https://github.com/reanahub/reana-commons/issues/588)) ([a3024b8](https://github.com/reanahub/reana-commons/commit/a3024b8fbde529f3c9e48027f355903a3402bab0))
* **python:** pin google-auth for Python 3.8 compatibility ([#510](https://github.com/reanahub/reana-commons/issues/510)) ([c35eeca](https://github.com/reanahub/reana-commons/commit/c35eecacde97e86c3286e47074a41b6e5d38d0b0))
* **python:** pin setuptools below 81 ([#513](https://github.com/reanahub/reana-commons/issues/513)) ([e435058](https://github.com/reanahub/reana-commons/commit/e435058fb4169c3457dbb51305504bf7fa5168e0))
* **python:** remove kubernetes upper version pin ([#520](https://github.com/reanahub/reana-commons/issues/520)) ([ca531ff](https://github.com/reanahub/reana-commons/commit/ca531ff719587e2bda3155b178940a8497c89dfe))
* **python:** upgrade to Snakemake 9.16.3 ([#514](https://github.com/reanahub/reana-commons/issues/514)) ([621d52e](https://github.com/reanahub/reana-commons/commit/621d52e8ce68172033f2f73b3c8fa0a8c9b42a1f))
* **python:** upgrade to Snakemake 9.22.0 ([#540](https://github.com/reanahub/reana-commons/issues/540)) ([8a9afeb](https://github.com/reanahub/reana-commons/commit/8a9afebb567fae2d0d6ed8d9462e904f9ba3cc2a))
* **python:** upgrade to Snakemake 9.27.0 ([#566](https://github.com/reanahub/reana-commons/issues/566)) ([7f17e7a](https://github.com/reanahub/reana-commons/commit/7f17e7a5f0c1347155054034d2072ba4a30bd7df))
* **python:** upgrade to Snakemake 9.27.2 ([#595](https://github.com/reanahub/reana-commons/issues/595)) ([7d839dd](https://github.com/reanahub/reana-commons/commit/7d839dd894b662d1adb3ee52773c30f1614838a4))
* **python:** upgrade to yadage 0.21.2 ([#585](https://github.com/reanahub/reana-commons/issues/585)) ([19d4a3c](https://github.com/reanahub/reana-commons/commit/19d4a3ca69768be8ded576a59ec9819a16429eed)), refs [#584](https://github.com/reanahub/reana-commons/issues/584)
* **python:** upgrade wcmatch for faster wildcard matching ([#594](https://github.com/reanahub/reana-commons/issues/594)) ([0740bd7](https://github.com/reanahub/reana-commons/commit/0740bd7e418966d3f463ef66357aeea613d33b28))


### Features

* **api:** publish OIDC contracts and isolate API clients ([#545](https://github.com/reanahub/reana-commons/issues/545)) ([0ce595a](https://github.com/reanahub/reana-commons/commit/0ce595a4fbeb00436a4472c71aa17434ad760b59))
* **config:** replace global workflow cap with per-backend caps ([#541](https://github.com/reanahub/reana-commons/issues/541)) ([a1c1d1c](https://github.com/reanahub/reana-commons/commit/a1c1d1c045dc2aefdb5f9ad2af86db50727002b1))
* **k8s:** harden kerberos sidecars for non-root ([#549](https://github.com/reanahub/reana-commons/issues/549)) ([409d1c6](https://github.com/reanahub/reana-commons/commit/409d1c6712e445994152235c5eacee2d12466bfc))
* **k8s:** set explicit runAsNonRoot on Kerberos sidecars ([#534](https://github.com/reanahub/reana-commons/issues/534)) ([e92b4a9](https://github.com/reanahub/reana-commons/commit/e92b4a90d15fcb5caf4ec51b5af21f3160cf855c))
* **openapi:** add CLI login callback port to server spec ([#570](https://github.com/reanahub/reana-commons/issues/570)) ([fe3eeb8](https://github.com/reanahub/reana-commons/commit/fe3eeb87e3b0893c73de1e7a33634be9d02d7108))
* **openapi:** add delete token management endpoint ([#529](https://github.com/reanahub/reana-commons/issues/529)) ([757d2eb](https://github.com/reanahub/reana-commons/commit/757d2eb8666e3d6be6882afd8cd3e06c293d64b5))
* **openapi:** add gitlab_host to info endpoint ([#498](https://github.com/reanahub/reana-commons/issues/498)) ([d7c27ac](https://github.com/reanahub/reana-commons/commit/d7c27aced2987bf3e69ddd41c3a4ae2b126f591d))
* **openapi:** add info on Kubernetes job user ID minimum ([#531](https://github.com/reanahub/reana-commons/issues/531)) ([de7198f](https://github.com/reanahub/reana-commons/commit/de7198f06622347c3d0e0518d95df879600d9ff6))
* **openapi:** add K8s resource requests and limits in reana.yaml ([#486](https://github.com/reanahub/reana-commons/issues/486)) ([c782a14](https://github.com/reanahub/reana-commons/commit/c782a14bd7625647515b903743a725b85f53551a))
* **openapi:** add quota management endpoint ([#505](https://github.com/reanahub/reana-commons/issues/505)) ([1646408](https://github.com/reanahub/reana-commons/commit/1646408f7bcaeff9ae174c3609e3c1b3912f0858))
* **openapi:** add quota period endpoint ([#521](https://github.com/reanahub/reana-commons/issues/521)) ([a4f99dd](https://github.com/reanahub/reana-commons/commit/a4f99dd193a654b7a09c64d379d1f83a1d7cf8dc))
* **openapi:** add vetted workflow images to info endpoint ([#497](https://github.com/reanahub/reana-commons/issues/497)) ([228e358](https://github.com/reanahub/reana-commons/commit/228e358545c2720aa69e50a59252a4eb88982541))
* **openapi:** sync bundled specs with components ([#523](https://github.com/reanahub/reana-commons/issues/523)) ([a8703f0](https://github.com/reanahub/reana-commons/commit/a8703f07ebfcf659fe10d4c904d9b3d28ae1c00e))
* **publisher:** publish workflow status via job controller ([#604](https://github.com/reanahub/reana-commons/issues/604)) ([bb152ce](https://github.com/reanahub/reana-commons/commit/bb152ce865cdbd8d9a7b4f4f3d2fc01b1864b958))
* **pytest:** add reana_commons.testing pytest plugin ([#524](https://github.com/reanahub/reana-commons/issues/524)) ([2555d25](https://github.com/reanahub/reana-commons/commit/2555d251958b769f35a113739f37ab79682425c0))
* **schema:** add HTCondor CPU/memory/disk/requirements hints ([#537](https://github.com/reanahub/reana-commons/issues/537)) ([23a257a](https://github.com/reanahub/reana-commons/commit/23a257a874a6e8ed1a91aaf0ca9d2528a9813c52))
* **specification:** resolve parameter files before loading ([#592](https://github.com/reanahub/reana-commons/issues/592)) ([accd2fd](https://github.com/reanahub/reana-commons/commit/accd2fd3813f5ea460b4809529d47d711acd3740))
* **utils:** rename Dask objects to use reana-run-dask prefix ([#630](https://github.com/reanahub/reana-commons/issues/630)) ([6fbf906](https://github.com/reanahub/reana-commons/commit/6fbf906347579c3978ec8e17a83813386bed3bfd))
* **validation:** extract CWL/Yadage/serial image helpers ([#497](https://github.com/reanahub/reana-commons/issues/497)) ([4dce11e](https://github.com/reanahub/reana-commons/commit/4dce11e03c55e1007cc2472749e604cb0e2b7bea))
* **validation:** support server-side workflow validation ([#547](https://github.com/reanahub/reana-commons/issues/547)) ([0ad7953](https://github.com/reanahub/reana-commons/commit/0ad79534517b580592afb416dcb3b2569d8f7409))


### Bug fixes

* **config:** use glob for egg-info in flake8 exclude ([#493](https://github.com/reanahub/reana-commons/issues/493)) ([fe6cc0b](https://github.com/reanahub/reana-commons/commit/fe6cc0b1a319aeb6ef323b121eab272e8a478be5))
* **gherkin:** correct output, Yadage log and checksum tests ([#612](https://github.com/reanahub/reana-commons/issues/612)) ([50f9fd9](https://github.com/reanahub/reana-commons/commit/50f9fd96f56424b58238ebd34d7bdd2cb32300a5))
* **gherkin:** explain failed test steps with clear sentences ([#611](https://github.com/reanahub/reana-commons/issues/611)) ([c4fd93c](https://github.com/reanahub/reana-commons/commit/c4fd93ce5f96d39c01ff02f659d13c245eb0f3ed))
* **gherkin:** read structured workflow logs in analysis tests ([#627](https://github.com/reanahub/reana-commons/issues/627)) ([b56df33](https://github.com/reanahub/reana-commons/commit/b56df33fb380faa134bb9eb84831de272d847f2e))
* **gherkin:** stop logging failed scenarios as errors ([#609](https://github.com/reanahub/reana-commons/issues/609)) ([296670c](https://github.com/reanahub/reana-commons/commit/296670c2152d183c29ab233d467c4d476c3f0103))
* **openapi:** accept conflicts when opening interactive sessions ([#632](https://github.com/reanahub/reana-commons/issues/632)) ([1bae871](https://github.com/reanahub/reana-commons/commit/1bae871f644f8feb137d5687114b3cf6bb7b6981))
* **openapi:** accept JSON booleans and numbers in cluster info ([#614](https://github.com/reanahub/reana-commons/issues/614)) ([8c80d1f](https://github.com/reanahub/reana-commons/commit/8c80d1f93d82088ef01343b2da56e981898a64ea))
* **openapi:** accept only `stop` and `deleted` status changes ([#620](https://github.com/reanahub/reana-commons/issues/620)) ([a4951bc](https://github.com/reanahub/reana-commons/commit/a4951bcda1bb197b07a1205301dd9b0e7b68f834))
* **openapi:** accept unknown workspace sizes in workflow lists ([#613](https://github.com/reanahub/reana-commons/issues/613)) ([687dced](https://github.com/reanahub/reana-commons/commit/687dced238af781e5369a0f95a6d8f41314bd463))
* **openapi:** accept unset full names as `null` ([#619](https://github.com/reanahub/reana-commons/issues/619)) ([054d33b](https://github.com/reanahub/reana-commons/commit/054d33bc4b0a94cab56a06e0cdb317848ef16921))
* **openapi:** accept user `id` and new secret types ([#619](https://github.com/reanahub/reana-commons/issues/619)) ([097757e](https://github.com/reanahub/reana-commons/commit/097757e1722cfcd4fe98c09261e5c3aa82c67b5d))
* **openapi:** add gitlab_host schema definition ([#511](https://github.com/reanahub/reana-commons/issues/511)) ([b1eb50d](https://github.com/reanahub/reana-commons/commit/b1eb50d47cdaeee6b4ab2aef6e70f43a5555e8dd))
* **openapi:** describe workflow tests and workspace ([#629](https://github.com/reanahub/reana-commons/issues/629)) ([2349dcf](https://github.com/reanahub/reana-commons/commit/2349dcf120c865574cc5405307d0a67e8a92eb7b))
* **openapi:** report when workspace comparisons are incomplete ([#625](https://github.com/reanahub/reana-commons/issues/625)) ([3864ba9](https://github.com/reanahub/reana-commons/commit/3864ba92628d54c6e72655a87fbc61f92f5bb6a3))
* **openapi:** sync specifications with released components ([#568](https://github.com/reanahub/reana-commons/issues/568)) ([cac4a5d](https://github.com/reanahub/reana-commons/commit/cac4a5df78213c6061ad7a370748af78f21b034e))
* **openapi:** sync vetted container wording with reana-server ([#538](https://github.com/reanahub/reana-commons/issues/538)) ([f2ed9a1](https://github.com/reanahub/reana-commons/commit/f2ed9a186ab40410d288029d7552f831132142d3))
* **openapi:** sync workflow diffs as structured JSON ([#624](https://github.com/reanahub/reana-commons/issues/624)) ([bf68769](https://github.com/reanahub/reana-commons/commit/bf687699b140ab9c39d95196a7f1569c7db435ed))
* **openapi:** sync workflow logs as structured JSON ([#627](https://github.com/reanahub/reana-commons/issues/627)) ([81d14a8](https://github.com/reanahub/reana-commons/commit/81d14a8c19873920b7b480554fa095d5f7bddd79))
* **openapi:** update server and job controller schemas ([#488](https://github.com/reanahub/reana-commons/issues/488)) ([c782a14](https://github.com/reanahub/reana-commons/commit/c782a14bd7625647515b903743a725b85f53551a))
* **schema:** accept unpacked_img as serial step property ([#532](https://github.com/reanahub/reana-commons/issues/532)) ([e7b04e5](https://github.com/reanahub/reana-commons/commit/e7b04e5de94fdb7923b28ad6c078acc4d0a677dd)), refs [#530](https://github.com/reanahub/reana-commons/issues/530)
* **snakemake:** avoid false parameter validation warnings ([#573](https://github.com/reanahub/reana-commons/issues/573)) ([28c7642](https://github.com/reanahub/reana-commons/commit/28c7642cf3061ae5e3abc44bd066ad27643b2ca9)), refs [#571](https://github.com/reanahub/reana-commons/issues/571) [#572](https://github.com/reanahub/reana-commons/issues/572)
* **snakemake:** load rules with function values ([#575](https://github.com/reanahub/reana-commons/issues/575)) ([c307ee4](https://github.com/reanahub/reana-commons/commit/c307ee439ac168e810ba93e6ae5df8feadfce295)), refs [#574](https://github.com/reanahub/reana-commons/issues/574)
* **snakemake:** validate workflow container images ([#542](https://github.com/reanahub/reana-commons/issues/542)) ([d767e1f](https://github.com/reanahub/reana-commons/commit/d767e1f7cb6f43e2d27f34ead8998d92e4eb88d7))
* **utils:** keep disk usage within the workspace ([#603](https://github.com/reanahub/reana-commons/issues/603)) ([6f962bf](https://github.com/reanahub/reana-commons/commit/6f962bf8f9a3e645cbd9e2794cdb37f4b885139b))
* **validation:** add missing properties to analysis schema ([#499](https://github.com/reanahub/reana-commons/issues/499)) ([65caae7](https://github.com/reanahub/reana-commons/commit/65caae7d7fb7b1188944a9210a32594088a3af17))
* **validation:** check Dask images against the vetted image list ([#602](https://github.com/reanahub/reana-commons/issues/602)) ([d3ea86e](https://github.com/reanahub/reana-commons/commit/d3ea86ea8ad07b6c278c34e0e43350bdf6fca1cf))
* **validation:** drop duplicate error prefix from option errors ([#609](https://github.com/reanahub/reana-commons/issues/609)) ([ab4957f](https://github.com/reanahub/reana-commons/commit/ab4957f07ff34b0dcbc730327916dbcd8e40964d))
* **validation:** reject workflow names over the maximum length ([#569](https://github.com/reanahub/reana-commons/issues/569)) ([c69d8fa](https://github.com/reanahub/reana-commons/commit/c69d8faccfa3a6a2ca9c8552f36af7dc6707c940))
* **workspace:** create files without executable bits ([#551](https://github.com/reanahub/reana-commons/issues/551)) ([e9341f0](https://github.com/reanahub/reana-commons/commit/e9341f05a0a4c0226b0a369fd01eb82c9c423d97))


### Code refactoring

* **config:** replace deprecated pkg_resources ([#503](https://github.com/reanahub/reana-commons/issues/503)) ([a4d08b5](https://github.com/reanahub/reana-commons/commit/a4d08b56695033c8078b054fe33bf8b2f9bd34c4)), refs [#502](https://github.com/reanahub/reana-commons/issues/502)


### Code style

* **openapi:** exclude OpenAPI specs from Prettier formatting ([#518](https://github.com/reanahub/reana-commons/issues/518)) ([6ea4a3f](https://github.com/reanahub/reana-commons/commit/6ea4a3fea9d9367406fe1af3edf6ac4c26e5df22))
* **python:** adapt code base to the new black version ([#511](https://github.com/reanahub/reana-commons/issues/511)) ([0050988](https://github.com/reanahub/reana-commons/commit/005098867b0b386c8869216542cdcc6b63b0b9e8))


### Test suite

* **api-client:** use mock.Mock to match cache isinstance check ([#526](https://github.com/reanahub/reana-commons/issues/526)) ([65309d3](https://github.com/reanahub/reana-commons/commit/65309d34935a061706f08b4b97dcafc1f2abc439))
* **specification:** cover Snakemake container image extraction ([#588](https://github.com/reanahub/reana-commons/issues/588)) ([40077ad](https://github.com/reanahub/reana-commons/commit/40077adb5984a285066db32b5a9c50b3076cb4eb))


### Continuous integration

* **actions:** upgrade GitHub actions to latest versions ([#607](https://github.com/reanahub/reana-commons/issues/607)) ([9a27016](https://github.com/reanahub/reana-commons/commit/9a27016428563ed4b56b26d6c06ca47a7421e6da))
* **commitlint:** fix local running of commit linter on macOS ([#496](https://github.com/reanahub/reana-commons/issues/496)) ([cbdd7ab](https://github.com/reanahub/reana-commons/commit/cbdd7ab92cf21d701ffc1e5bcc57bc62268300cd))
* **jsonlint:** add JSON linting checks ([#516](https://github.com/reanahub/reana-commons/issues/516)) ([c9eeb60](https://github.com/reanahub/reana-commons/commit/c9eeb608483297a021ced5f05f3ae0610a5f00ba))
* **markdownlint:** add Markdown linting checks ([#516](https://github.com/reanahub/reana-commons/issues/516)) ([ce54097](https://github.com/reanahub/reana-commons/commit/ce5409738f4e5642ef558a7dbb76ba9ef5cd6471))
* **prettier:** add Prettier code formatting checks ([#516](https://github.com/reanahub/reana-commons/issues/516)) ([06cd6ab](https://github.com/reanahub/reana-commons/commit/06cd6abc685df8993a960dd531f9aedcb9a3e58f))
* **release-please:** upgrade action to v5 ([#559](https://github.com/reanahub/reana-commons/issues/559)) ([660d8cd](https://github.com/reanahub/reana-commons/commit/660d8cd5adde55f7ce033801a58c7c42fb566662))
* **run-tests:** add usage help and refactor options ([#516](https://github.com/reanahub/reana-commons/issues/516)) ([1f24d95](https://github.com/reanahub/reana-commons/commit/1f24d95bcf768db422a2c7b62e66dae173624afb))
* **run-tests:** use clear headings and highlight errors ([#609](https://github.com/reanahub/reana-commons/issues/609)) ([bbd09f8](https://github.com/reanahub/reana-commons/commit/bbd09f8b53b0a41f451accb2bca7eb385d7c5dbc))
* **runners:** upgrade CI runners to Ubuntu 22.04 ([#490](https://github.com/reanahub/reana-commons/issues/490)) ([c782a14](https://github.com/reanahub/reana-commons/commit/c782a14bd7625647515b903743a725b85f53551a))
* **runners:** upgrade CI runners to Ubuntu 22.04 ([#490](https://github.com/reanahub/reana-commons/issues/490)) ([6a582a9](https://github.com/reanahub/reana-commons/commit/6a582a946d52eae76b69d87ce3995a172867b8ba))
* **shfmt:** add shfmt code formatting checks ([#516](https://github.com/reanahub/reana-commons/issues/516)) ([22590a0](https://github.com/reanahub/reana-commons/commit/22590a09383b16f9ec32f6856cff7289777eaa8c))
* **yamllint:** add YAML linting checks ([#516](https://github.com/reanahub/reana-commons/issues/516)) ([92a434e](https://github.com/reanahub/reana-commons/commit/92a434ece21855907ce9cca2bbcca2db715ebcdf))


### Documentation

* **openapi:** add 400 response to GitLab projects endpoint ([#599](https://github.com/reanahub/reana-commons/issues/599)) ([17ac7d8](https://github.com/reanahub/reana-commons/commit/17ac7d889f6065c42a99e6076fc6d138f8ed98b8))
* **openapi:** clarify the brief option of workflow diffs ([#626](https://github.com/reanahub/reana-commons/issues/626)) ([a836e6b](https://github.com/reanahub/reana-commons/commit/a836e6b440e2d8784fceeb2bfc5acbb6e2505dc7))
* **openapi:** merge duplicate 503 responses of reana-server ([#582](https://github.com/reanahub/reana-commons/issues/582)) ([c0f6e6b](https://github.com/reanahub/reana-commons/commit/c0f6e6b811bd5f664a70258955c1912452bd8546))
* **openapi:** remove version clause from reana.yaml example ([#598](https://github.com/reanahub/reana-commons/issues/598)) ([230f8d2](https://github.com/reanahub/reana-commons/commit/230f8d2c9a12b4dd93903681de9ac2c2510891d3))
* **openapi:** sync 413 response of workflow creation ([#601](https://github.com/reanahub/reana-commons/issues/601)) ([2cce2d8](https://github.com/reanahub/reana-commons/commit/2cce2d89ee428d5f839ce0e22f3da22cede5ae9a))
* **openapi:** sync launch warning schema ([#562](https://github.com/reanahub/reana-commons/issues/562)) ([3a8fb81](https://github.com/reanahub/reana-commons/commit/3a8fb81281bae8c8402f89e5216281e4e787514e))
* **openapi:** sync workflow status without job logs ([#623](https://github.com/reanahub/reana-commons/issues/623)) ([daea011](https://github.com/reanahub/reana-commons/commit/daea01165d63a7ea6286bf442a84d1c4c31e66ee))

## [0.9.11](https://github.com/reanahub/reana-commons/compare/0.9.10...0.9.11) (2025-04-07)

### Bug fixes

* **openapi:** update server and job controller schemas ([#488](https://github.com/reanahub/reana-commons/issues/488)) ([b7e6b98](https://github.com/reanahub/reana-commons/commit/b7e6b98650566ee15277058c7da6636c94f343ef))

## [0.9.10](https://github.com/reanahub/reana-commons/compare/0.9.9...0.9.10) (2025-04-04)

### Features

* **openapi:** add K8s resource requests and limits in reana.yaml ([#486](https://github.com/reanahub/reana-commons/issues/486)) ([53457cb](https://github.com/reanahub/reana-commons/commit/53457cbc6a431561d299554842e2ad4affade13d))

## [0.9.9](https://github.com/reanahub/reana-commons/compare/0.9.8...0.9.9) (2024-11-28)

### Build

* **python:** add support for Python 3.13 ([#480](https://github.com/reanahub/reana-commons/issues/480)) ([5de7605](https://github.com/reanahub/reana-commons/commit/5de760512a3aa86282a9dc31ac031773ddf49ef6))

### Features

* **schema:** allow Compute4PUNCH backend options ([#445](https://github.com/reanahub/reana-commons/issues/445)) ([0570f4a](https://github.com/reanahub/reana-commons/commit/0570f4ade9135a2d340009d2091c97dfc81a2e60))

### Bug fixes

* **config:** remove hard-coded component host name domain ([#458](https://github.com/reanahub/reana-commons/issues/458)) ([f2faeaa](https://github.com/reanahub/reana-commons/commit/f2faeaa76f42c4484db70766fc1d7a3a122ee38f)), closes [#457](https://github.com/reanahub/reana-commons/issues/457)

### Continuous integration

* **actions:** pin setuptools 70 ([#479](https://github.com/reanahub/reana-commons/issues/479)) ([b80bc70](https://github.com/reanahub/reana-commons/commit/b80bc707fa9311e3e5d00ea71bb17f853845d6bf))

## [0.9.8](https://github.com/reanahub/reana-commons/compare/0.9.7...0.9.8) (2024-03-01)

### Build

* **python:** change extra names to comply with PEP 685 ([#446](https://github.com/reanahub/reana-commons/issues/446)) ([9dad6da](https://github.com/reanahub/reana-commons/commit/9dad6da7b80bc07423d45dab7b6799911740a082))
* **python:** require smart-open&lt;7 for Python 3.6 ([#446](https://github.com/reanahub/reana-commons/issues/446)) ([17fd581](https://github.com/reanahub/reana-commons/commit/17fd581d4928d5c377f67bcb77c4f245e661c395))
* **python:** restore snakemake `reports` extra ([#446](https://github.com/reanahub/reana-commons/issues/446)) ([904178f](https://github.com/reanahub/reana-commons/commit/904178fe454b9af39164a0c327f1ecd1663132af))

### Continuous integration

* **commitlint:** allow release commit style ([#447](https://github.com/reanahub/reana-commons/issues/447)) ([1208ccf](https://github.com/reanahub/reana-commons/commit/1208ccf2de844afe788d7bbccbd4f63b24af427e))

## [0.9.7](https://github.com/reanahub/reana-commons/compare/0.9.6...0.9.7) (2024-02-20)

### Build

* **snakemake:** require pulp&lt;2.8.0 ([#444](https://github.com/reanahub/reana-commons/issues/444)) ([5daa109](https://github.com/reanahub/reana-commons/commit/5daa109a58066126c2d8a35e7cd7da70d4137f62))

### Documentation

* **authors:** complete list of contributors ([#442](https://github.com/reanahub/reana-commons/issues/442)) ([4a74c10](https://github.com/reanahub/reana-commons/commit/4a74c10e7a248f580778ebc772bffe94e533e7ed))

## [0.9.6](https://github.com/reanahub/reana-commons/compare/0.9.5...0.9.6) (2024-02-13)

### Features

* **config:** allow customisation of runtime group name ([#440](https://github.com/reanahub/reana-commons/issues/440)) ([5cec305](https://github.com/reanahub/reana-commons/commit/5cec30561ba21e2ea695e20eaea8171226f06e52))
* **snakemake:** upgrade to Snakemake 7.32.4 ([#435](https://github.com/reanahub/reana-commons/issues/435)) ([20ae9ce](https://github.com/reanahub/reana-commons/commit/20ae9cebf19a1fdb77ad08956db04ef026521b5d))

### Bug fixes

* **cache:** handle deleted files when calculating access times ([#437](https://github.com/reanahub/reana-commons/issues/437)) ([698900f](https://github.com/reanahub/reana-commons/commit/698900fc63e20bd54dcc4a5faa6cac0be5d0d8de))

### Code refactoring

* **docs:** move from reST to Markdown ([#441](https://github.com/reanahub/reana-commons/issues/441)) ([36ce4e0](https://github.com/reanahub/reana-commons/commit/36ce4e0a86484e3a7006e20545a892424ce0f3a2))

### Continuous integration

* **commitlint:** addition of commit message linter ([#432](https://github.com/reanahub/reana-commons/issues/432)) ([a67906f](https://github.com/reanahub/reana-commons/commit/a67906fe8620e1f624e24e8a4511694a9b60378d))
* **commitlint:** check for the presence of concrete PR number ([#438](https://github.com/reanahub/reana-commons/issues/438)) ([d3035dc](https://github.com/reanahub/reana-commons/commit/d3035dc12cecf16edcbec462dfdb1386da16f6d6))
* **release-please:** initial configuration ([#432](https://github.com/reanahub/reana-commons/issues/432)) ([687f2f4](https://github.com/reanahub/reana-commons/commit/687f2f4ea8c5c49a70c6f121faf7e59a98dd3138))
* **shellcheck:** check all shell scripts recursively ([#436](https://github.com/reanahub/reana-commons/issues/436)) ([709a685](https://github.com/reanahub/reana-commons/commit/709a685b3a8586b069a98c0338283a6bd2721005))
* **shellcheck:** fix exit code propagation ([#438](https://github.com/reanahub/reana-commons/issues/438)) ([85d9a2a](https://github.com/reanahub/reana-commons/commit/85d9a2a68e3929f442e03d5422a37ffd6b7169c6))

## 0.9.5 (2023-12-15)

* Fixes installation by pinning `bravado-core` to versions lower than 6.1.1.

## 0.9.4 (2023-11-30)

* Changes the REANA specification schema to use the `draft-07` version of the JSON Schema specification.
* Changes validation of REANA specification to expose functions for loading workflow input parameters and workflow specifications.
* Changes validation of REANA specification to make the `environment` property mandatory for the steps of serial workflows.
* Changes validation of REANA specification to raise a warning for unexpected properties for the steps of serial workflows.
* Changes CVMFS support to allow users to automatically mount any available repository.
* Fixes the mounting of CVMFS volumes for the REANA deployments that use non-default Kubernetes namespace.

## 0.9.3 (2023-09-26)

* Adds support for Python 3.12.
* Adds the OpenAPI specification support for `prune_workspace` endpoint that allows to delete files that are neither inputs nor outputs from the workspace.
* Adds support for `tests.files` in `reana.yaml` allowing to specify Gherkin feature files for testing runnable examples.
* Changes the OpenAPI specification to include the `run_stopped_at` property in the workflow progress information returned by the workflow list and workflow status endpoints.
* Changes the OpenAPI specification to include the `maximum_interactive_session_inactivity_period` value to the `info` endpoint.
* Changes the email sending utility to allow configuring authentication and encryption options.
* Changes validation of REANA specification to emit warnings about unknown properties.
* Fixes the verbs used to describe changes to the status of a workflow in order to avoid incorrect grammatical phrases such as `workflow has been failed`.
* Fixes the loading of Snakemake and CWL workflow specifications when no parameters are specified.
* Fixes the OpenAPI specification of GitLab OAuth endpoint return statuses.
* Fixes container image names to be Podman-compatible.
* Fixes the email sending utility to not send emails when notifications are disabled globally.

## 0.9.2.1 (2023-07-19)

* Changes `PyYAML` dependency version bounds in order to fix installation on Python 3.10+.

## 0.9.2 (2023-02-10)

* Fixes `wcmatch` dependency version specification.

## 0.9.1 (2023-01-18)

* Changes Kerberos renew container's configuration to log each ticket renewal.

## 0.9.0 (2022-12-13)

* Adds support for Python 3.11.
* Adds support for Rucio.
* Adds REANA specification validation and loading logic from `reana-client`.
* Adds common utility functions for managing workspace files.
* Adds OpenAPI specification support for `launch` endpoint that allows running workflows from remote sources.
* Adds OpenAPI specification support for `get_workflow_retention_rules` endpoint that allows to retrieve the workspace file retention rules of a workflow.
* Adds generation of Kerberos init and renew container's configuration.
* Adds support for Unicode characters inside email body.
* Changes OpenAPI specification to include missing response schema elements and some other small enhancements.
* Changes the Kubernetes Python client to use the `networking/v1` API.
* Changes REANA specification loading functionality to allow specifying different working directories.
* Changes REANA specification to allow enabling Kerberos for the whole workflow.
* Changes REANA specification to allow specifying `retention_days` for the workflow.
* Changes REANA specification to allow specifying `slurm_partition` and `slurm_time` for Slurm compute backend jobs.
* Changes the loading of Snakemake specifications to preserve the current working directory.
* Fixes the submission of jobs by stripping potential leading and trailing whitespaces in Docker image names.

## 0.8.5 (2022-02-23)

* Adds `retry_count` parameter to WorkflowSubmissionPublisher.

## 0.8.4 (2022-02-08)

* Adds new configuration variable to toggle Kubernetes security context. (`K8S_USE_SECURITY_CONTEXT`)
* Changes installation to revert `Yadage` dependency versions.

## 0.8.3 (2022-02-04)

* Changes installation to remove upper version pin on `kombu`.

## 0.8.2 (2022-02-01)

* Adds support for Python 3.10.
* Adds workflow name validation utility.
* Changes `Snakemake` loaded specification to include compute backends.
* Changes OpenAPI specification with respect to return supported compute backends in `info` endpoint.
* Fixes file system usage calculation on CephFS shares in `get_disk_usage` utility function.

## 0.8.1 (2021-12-21)

* Adds OpenAPI specification support for `kubernetes_job_timeout` handling.
* Changes OpenAPI specification for cluster health status endpoint.
* Changes Yadage dependencies to allow 0.21.x patchlevel-version updates.
* Changes installation to require Python-3.6 or higher versions.

## 0.8.0 (2021-11-22)

* Adds `get_disk_usage` utility function to calculate disk usage for a directory.
* Adds `Yadage` workflow specification loading utilities.
* Adds workspace validation utilities.
* Adds `Snakemake` workflow engine integration.
* Adds custom objects API instance to k8s client.
* Adds available worklow engines configuration.
* Adds environment variable to define time between job controller connection checks.
* Adds cluster health status endpoint.
* Adds OpenAPI specifications with respect to user quotas.
* Changes `workflow-submission` queue as a priority queue and allows to set the priority number on workflow submission.
* Changes OpenAPI specifications with respect to turning `workspaces` endpoint into `info`.
* Changes publisher logging level on error callback.
* Removes support for Python 2.

## 0.7.5 (2021-07-02)

* Adds support for glob patterns when listing workflow files.
* Adds support for specifying `kubernetes_memory_limit` for Kubernetes compute backend jobs.

## 0.7.4 (2021-03-17)

* Adds new functions to serialise/deserialise job commands between REANA components.
* Changes `reana_ready` function location to REANA-Server.

## 0.7.3 (2021-02-22)

* Adds new configuration variable to toggle runtime user jobs clean up depending on their statuses. (`REANA_RUNTIME_KUBERNETES_KEEP_ALIVE_JOBS_WITH_STATUSES`)
* Adds central class to instantiate workflow engines with more resilience. (`workflow_engine.create_workflow_engine_command`)

## 0.7.2 (2021-02-02)

* Adds support for Python 3.9.
* Fixes minor code warnings.
* Fixes a helper function that calculates directory hashes.
* Changes OpenAPI specifications with respect to sign-up form.
* Changes OpenAPI specifications with respect to email confirmation.
* Changes CI system to include Python flake8 checker.

## 0.7.1 (2020-11-09)

* Adds support for restarting yadage workflows (through `accept_metadir` operational option).
* Allows `htcondor_max_runtime` and `htcondor_accounting_group` to be specified for HTC jobs.
* Adds new field in REANA-Server OpenAPI spec to return server version.
* Changes CI system from Travis to GitHub Actions.

## 0.7.0 (2020-10-20)

* Adds new utility to send emails.
* Adds centralised validation utility for workflow operational options.
* Adds new configuration variable to set the maximum number of running workflows. (`REANA_MAX_CONCURRENT_BATCH_WORKFLOWS`)
* Adds new configuration variable to set prefix of REANA cluster component names. (`REANA_COMPONENT_PREFIX`)
* Adds new configuration variable for the runtime pod node selector label. (`REANA_RUNTIME_KUBERNETES_NODE_LABEL`)
* Adds new configuration variable to define the Kubernetes namespace in which REANA infrastructure components run. (`REANA_INFRASTRUCTURE_KUBERNETES_NAMESPACE`)
* Adds new configuration variable to define the Kubernetes namespace in which REANA runtime components components run. (`REANA_RUNTIME_KUBERNETES_NAMESPACE`)
* Adds possibility to specify unpacked container images for running jobs.
* Adds support for `initfiles` operational option for the Yadage workflow engine.
* Fixes memory leak in Bravado client instantiation.
* Changes CephFS Persistent Volume Claim name. (`REANA_SHARED_PVC_NAME`)
* Changes default logging level to `INFO`.
* Changes default CVMFS volume list to include LHCb Gaudi related workflows.
* Changes code formatting to respect `black` coding style.
* Changes underlying requirements to use Kubernetes Python library version 11.
* Changes underlying requirements to use latest CVMFS CSI driver version.
* Changes documentation to single-page layout.

## 0.6.1 (2020-05-25)

* Upgrades Kubernetes Python client.

## 0.6.0 (2019-12-19)

* Adds new API for Gitlab integration.
* Adds new Kubernetes client API for ingresses.
* Adds new APIs for management of user secrets.
* Adds EOS storage Kubernetes configuration.
* Adds HTCondor and Slurm compute backends.
* Adds support for streaming file uploads.
* Allows unpacked CVMFS and CMS open data volumes.
* Adds Serial workflow step name and compute backend.
* Adds support for Python 3.8.

## 0.5.0 (2019-04-16)

* Centralises log level and log format configuration.
* Adds new utility to inspect the disk usage on a given workspace.
  (`get_workspace_disk_usage`)
* Introduces the module to share Celery tasks accross REANA
  components. (`tasks.py`)
* Introduces common Celery task to determine whether REANA can
  execute new workflows depending on a set of conditions
  such as running job count. (`reana_ready`, `check_predefined_conditions`,
  `check_running_job_count`)
* Allows the AMQP consumer to be configurable with multiple queues.
* Introduces new queue for workflow submission. (`workflow-submission`)
* Introduces new publisher for workflow submissions.
  (`WorkflowSubmissionPublisher`)
* Centralises Kubernetes API client configuration and initialisation.
* Adds Kubernetes specific configuration for CVMFS volumes as utils.
* Introduces a new method, `copy_openapi_specs`, to automatically move
  validated OpenAPI specifications from components to REANA Commons
  `openapi_specifications` directory.
* Centralises interactive session types.
* Introduces central REANA errors through the `errors.py` module.
* Skips SSL verification for all HTTPS requests performed with the
  `BaseAPIClient`.

## 0.4.0 (2018-11-06)

* Aggregates OpenAPI specifications of REANA components.
* Improves AMQP re-connection handling. Switches from `pika` to `kombu`.
* Enhances test suite and increases code coverage.
* Changes license to MIT.

## 0.3.1 (2018-09-04)

* Adds parameter expansion and validation utilities for parametrised Serial
  workflows.

## 0.3.0 (2018-08-10)

* Initial public release.
* Provides basic AMQP pub/sub methods for REANA components.
* Utilities for caching used in different REANA components.
* Click formatting helpers.
