%define debug_package %{nil}
%define name ocsinventory-relay
%define version 0.1.0
%define release 1
%define buildroot %(mktemp -ud %{_tmppath}/%{name}-%{version}-%{release}-XXXXXX)
%{!?_unitdir: %define _unitdir /usr/lib/systemd/system}

Name:           %{name}
Version:        %{version}
Release:        %{release}%{dist}
Summary:        OCS Inventory Relay

Group:          Applications/System
License:        GPLv3
URL:            https://github.com/leaoereno/OCSInventory-Relay

# A prebuilt static (CGO_ENABLED=0) binary for this spec's target
# architecture, not source - there is nothing to compile here.
Source0:        ocs-relay
Source1:        relay.yaml-sample
Source2:        ocsinventory-relay.service

BuildRoot:      %{buildroot}

Requires:       shadow-utils

AutoReqProv:    no

%description
TCP-passthrough relay that lets agents and the SNMP Scanner on an isolated
subnet reach an OCS Inventory backend through a single firewall rule,
instead of opening the whole subnet. Operates purely at the TCP level and
never terminates TLS, so agents keep validating the backend's real
certificate exactly as if the relay were not there.

%prep
# Nothing to unpack: Source0 is already a built, static binary.

%build
# Prebuilt binary: nothing to compile.

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}/usr/share/%{name}
install -m 0755 %{SOURCE0} %{buildroot}/usr/share/%{name}/ocs-relay

mkdir -p %{buildroot}%{_sysconfdir}/%{name}
install -m 0640 %{SOURCE1} %{buildroot}%{_sysconfdir}/%{name}/relay.yaml

mkdir -p %{buildroot}%{_unitdir}
cp %{SOURCE2} %{buildroot}%{_unitdir}/%{name}.service

%clean
rm -rf %{buildroot}

%files
%defattr(644, root, root, 755)
%attr(755, root, root) /usr/share/%{name}/ocs-relay
%attr(640, root, ocsrelay) %config(noreplace) %{_sysconfdir}/%{name}/relay.yaml
%{_unitdir}/%{name}.service

%pre
if ! getent passwd ocsrelay >/dev/null; then
    useradd --system --no-create-home --home-dir /nonexistent \
            --shell /sbin/nologin ocsrelay
fi

%post
systemctl daemon-reload

# Shipped disabled: nothing is configured yet at install time.
if [ "$1" = "1" ]; then
    echo "==============================================================================="
    echo "= OCS Inventory Relay installed.                                             ="
    echo "=                                                                             ="
    echo "= 1. Configure it:   /etc/ocsinventory-relay/relay.yaml                       ="
    echo "= 2. Start it:       systemctl enable --now ocsinventory-relay.service        ="
    echo "==============================================================================="
fi

%preun
if [ "$1" = "0" ]; then
    systemctl stop %{name}.service >/dev/null 2>&1 || true
    systemctl disable %{name}.service >/dev/null 2>&1 || true
fi

%postun
if [ "$1" = "0" ]; then
    if getent passwd ocsrelay >/dev/null; then
        userdel ocsrelay >/dev/null 2>&1 || true
    fi
    systemctl daemon-reload
fi

%changelog
* Wed Dec 02 2026 Rafael Leão Ereno <rafael.ereno.3@globalhitss.com.br> - 0.1.0-1
- Initial RPM
