<p align="center">
  <img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/lodestar-platform-256.png" width="128" alt="">
</p>

<h1 align="center">Lodestar</h1>

<p align="center"><strong>Build, check and ship every project the same way.</strong></p>

<p align="center">
  <a href="https://lodestar-platform.github.io">Docs</a> &nbsp;|&nbsp;
  <a href="https://lodestar-platform.github.io/build/start-a-project/">Start a project</a> &nbsp;|&nbsp;
  <a href="https://lodestar-platform.github.io/start-here/roadmap/">Roadmap</a>
</p>

Lodestar is an open-source platform for developers and small teams who run their own services. Start from the template, and your project gets its checks, signed releases and a way to run on Kubernetes. The template also works on its own.

## The repositories

<table>
  <tr>
    <td width="80" align="center"><img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/fullstack-template-256.png" width="56" height="56" alt=""></td>
    <td><a href="https://github.com/lodestar-platform/fullstack_template"><strong>fullstack_template</strong></a><br><strong>Start here.</strong> A service you can copy: a FastAPI backend, a Next.js or static Astro frontend, a Helm chart and the full CI.</td>
  </tr>
  <tr>
    <td width="80" align="center"><img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/pipelines-256.png" width="56" height="56" alt=""></td>
    <td><a href="https://github.com/lodestar-platform/pipelines"><strong>pipelines</strong></a><br>The checks every project shares: tests, security scans, signed images and the evidence behind each release. Projects call them by version.</td>
  </tr>
  <tr>
    <td width="80" align="center"><img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/charts-256.png" width="56" height="56" alt=""></td>
    <td><a href="https://github.com/lodestar-platform/charts"><strong>charts</strong></a><br>Shared Helm charts, released as signed packages: a service's objects, a project's namespaces, its secret store, and a guard against deleting what must stay.</td>
  </tr>
  <tr>
    <td width="80" align="center"><img src="https://raw.githubusercontent.com/lodestar-platform/.github/main/brand/icons/infra-256.png" width="56" height="56" alt=""></td>
    <td><a href="https://github.com/lodestar-platform/infra"><strong>infra</strong></a><br>The cluster on Google Cloud, the Cloudflare edge in front of it, and this organization's GitHub settings, all as OpenTofu code.</td>
  </tr>
</table>

## How a change reaches the cluster

1. A pull request runs the shared checks. One result, `CI OK`, decides whether it can merge.
2. The merge builds the images, scans them, and signs them without a stored key.
3. The deploy updates the cluster with exactly those images, named by their digests.

Next comes delivery by GitOps, where the cluster fetches its own state from Git. The [roadmap](https://lodestar-platform.github.io/start-here/roadmap/) shows what is finished and what is planned.

## Take part

Read [how to contribute](https://lodestar-platform.github.io/start-here/contribute/), or open an issue in the repository it concerns. Report a vulnerability in private, as the [security policy](https://github.com/lodestar-platform/fullstack_template/security/policy) says.
