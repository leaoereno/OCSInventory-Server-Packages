# OCS Inventory Server Packages

Packages repository for OCS Inventory Rework.

## Structure

```
ocsinventory-backend/
  rpm/
    sources/
      .env
      ocsinventory-backend.conf
      ocsinventory-backend.ini
      ocsinventory-backend-X.X.X.tar.gz
    specs/
      ocsinventory-backend.spec
  deb/
    ocsinventory-backend/
      debian/
      etc/nginx/sites-available/
        ocsinventory-backend
      etc/uwsgi/apps-available/
        ocsinventory-backend.ini
      usr/share/ocsinventory-backend/
  docker/
    X.X.X/
      files/
        nginx/
          ocsinventory-backend.conf
        uwsgi/
          uwsgi.ini
        ocsinventory-backend-X.X.X.tar.gz
      docker-compose.yml
      Dockerfile
      entrypoint.sh
ocsinventory-frontend/
  rpm/
    sources/
      ocsinventory-frontend.conf
      ocsinventory-frontend-X.X.X.tar.gz
    specs/
      ocsinventory-frontend.spec
  deb/
    ocsinventory-frontend/
      debian/
      etc/apache2/sites-available/
        ocsinventory-frontend.conf
      usr/share/ocsinventory-frontend/
  docker/
    X.X.X/
      files/
        ocsinventory-frontend.conf
        ocsinventory-frontend-X.X.X.tar.gz
      docker-compose.yml
      Dockerfile
ocsinventory-server/
  rpm/
    specs/
      ocsinventory-server.spec
  deb/
    ocsinventory-server/
      debian/
  docker/
    X.X.X/
      files/
        nginx/
          ocsinventory-backend.conf
      docker-compose.yml
```

```
ocsinventory-snmp-scanner/
  rpm/
    sources/
      ocsinventory-snmp-scanner.service
      ocsinventory-snmp-scanner.timer
    specs/
      ocsinventory-snmp-scanner.spec
  deb/
    ocsinventory-snmp-scanner/
      debian/
      lib/systemd/system/
        ocsinventory-snmp-scanner.service
        ocsinventory-snmp-scanner.timer
      usr/share/ocsinventory-snmp-scanner/
```

```
ocsinventory-agent/
  rpm/
    BUILD/
    BUILDROOT/
    RPMS/
    SOURCES/
      ocsinventory-cli
      install.sh
      uninstall.sh
      ocsinventory-agent.service
    SPECS/
      ocsinventory-agent.spec
    SRPMS/
  deb/
    ocsinventory-agent/
      debian/
      etc/ocsinventory-agent
        config.json
      usr/share/ocsinventory-agent/
        install.sh
        uninstall.sh
        ocsinventory-agent.service
        ocsinventory-cli
```

```
ocsinventory-relay/
  rpm/
    sources/
      ocs-relay
      relay.yaml-sample
      ocsinventory-relay.service
    specs/
      ocsinventory-relay.spec
  deb/
    ocsinventory-relay/
      debian/
      lib/systemd/system/
        ocsinventory-relay.service
      usr/share/ocsinventory-relay/
```

## OCS Relay packaging

[OCS Relay](https://github.com/leaoereno/OCSInventory-Relay) is not one of
the official components above and versions independently of them, so it is
not part of [release.yml](.github/workflows/release.yml)'s synchronized,
tag-triggered build. It is packaged by its own
[release-relay.yml](.github/workflows/release-relay.yml), triggered
manually (`workflow_dispatch`) once a new OCS Relay version has already
been tagged and released upstream. Unlike every component above, it ships
as a prebuilt static Go binary per architecture rather than an interpreted
source tree, so `debian/rules`/the `.spec` just install the matching binary
- nothing is compiled by `dpkg-buildpackage`/`rpmbuild`.

### Required secret: `RELAY_RELEASE_TOKEN`

`OCSInventory-Relay` is a private repository, so fetching its release
assets (the source tarball and the prebuilt binaries) needs a token with
read access to it - the `GITHUB_TOKEN` this workflow gets automatically
only covers this repo (`OCSInventory-Server-Packages`), not a different
private one.

Create a **fine-grained personal access token**, scoped to the single
repository `leaoereno/OCSInventory-Relay`, with **Contents: Read-only**
permission (nothing else), then set it as a secret on this repo:

```bash
gh secret set RELAY_RELEASE_TOKEN --repo leaoereno/OCSInventory-Server-Packages
```

(pastes the token value interactively; never pass it as a command-line
argument or commit it anywhere). Until this secret exists,
`release-relay.yml` falls back to `GITHUB_TOKEN` and fails with a 404
fetching the Relay release assets.

## Build .deb

For debian package creation instructions, see [DEBIAN.md](DEBIAN.md).

## Build .rpm

For Red Hat package creation instructions, see [REDHAT.md](REDHAT.md).

## Build docker

### Commands to build

```bash
docker build --pull --rm -f "X.X.X/Dockerfile" -t ocsinventory/ocsinventory-[backend|frontend]:X.X.X "X.X.X"
```

## Run docker-compose (server)

```bash
docker compose -f ocsinventory-server/docker/X.X.X/docker-compose.yml up -d
```
