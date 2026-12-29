<p align="center">
  <img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/lodestar-platform-256.png" width="128" alt="Lodestar Platform">
</p>

<h1 align="center">Lodestar Platform</h1>

<p align="center">A shared platform for running services: the infrastructure as code, the delivery pipelines, and a production-grade template to start a service from.</p>

<p align="center"><a href="https://lodestar-platform.github.io">Read the docs</a></p>

| | Repository | What it is |
|---|---|---|
| <img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/infra-256.png" width="56" alt=""> | [infra](https://github.com/lodestar-platform/infra) | The platform as code: a GKE cluster and the Cloudflare edge in front of it, in OpenTofu. CI plans every change, and applies one only after the owner approves it. |
| <img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/pipelines-256.png" width="56" alt=""> | [pipelines](https://github.com/lodestar-platform/pipelines) | Shared CI for every project: reusable workflows for the checks, the signed images and the evidence behind each release. A project calls them by version. |
| <img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/charts-256.png" width="56" alt=""> | [charts](https://github.com/lodestar-platform/charts) | Shared Helm charts, released as signed packages: a library for a service's objects, a project's namespaces, and its secret store. |
| <img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/fullstack-template-256.png" width="56" alt=""> | [fullstack_template](https://github.com/lodestar-platform/fullstack_template) | A production-grade service template: FastAPI with a Next.js or static Astro frontend, Helm, GitHub Actions and supply-chain hardening. |
