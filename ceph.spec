%define _disable_ld_no_undefined 1
%define _disable_rebuild_configure 1
%define _disable_lto 1
%ifarch aarch64
# Altra reports 160 CPUs. make -j160 is SIGKILL'd around 46% (684180).
%global _smp_ncpus_max 32
%endif
%ifarch znver1
# -j32 SIGKILL'd cc1plus on the large translation units (712546).
%global _smp_ncpus_max 8
%endif

%define maj0 0
%define major 1
%define maj2 2
%define libcephfs %mklibname cephfs %{maj2}
%define libcls %mklibname cls %{major}
%define librados %mklibname rados %{maj2}
%define libradosstriper %mklibname radosstriper %{major}
%define librbd %mklibname rbd %{major}
%define librgw %mklibname rgw %{maj2}
%define devname %mklibname ceph -d

Summary:	User space components of the Ceph file system
Name:		ceph
Version:	22.0.0
Release:	4
License:	GPLv2
Group:		System/Base
Url:		https://ceph.com
# Official tarball URLs 404 for this tag. The file is a make-dist
# archive (submodules, boost, liburing, prebuilt dashboard frontend).
Source0:	http://download.ceph.com/tarballs/%{name}-%{version}.tar.bz2
Source1:	ceph.rpmlintrc
# Arrow 19 is written for xsimd 13. Cooker xsimd 14 has a different API.
Source2:	xsimd-13.0.0.tar.gz
# Cooker has no libnbd. NBD migration sources stay off without it.
Patch0:		0001-make-libnbd-optional.patch
Patch1:		0002-memstore-static-library.patch
Patch2:		0003-erasure-code-option-headers.patch
Patch3:		0004-isal-fpic.patch
# librgw links rgw_common PRIVATE, so Boost::url is not on the consumer
# link line. ld.bfd then rejects the librgw file tests (684178, 684181).
Patch4:		0005-rgw-public-boost-url.patch
# fusestore and bundled BLAKE3 were shared but not installed (684237).
Patch5:		0006-fusestore-static-library.patch
Patch6:		0007-blake3-static-library.patch
# Boost.JSON 1.93 calls boost::charconv::to_chars from a header.
Patch7:		0008-boost-json-charconv.patch
# dropped (no longer applies): Patch1:		ceph-12.2.0-use-provided-cpu-flag-values.patch
# dropped (no longer applies): Patch2:		ceph-14.2.0-cflags.patch
# dropped (no longer applies): Patch4:		ceph-14.2.0-cython-0.29.patch
# dropped (no longer applies): Patch5:		ceph-14.2.0-boost-sonames.patch
BuildRequires:	boost-devel
BuildRequires:	boost-python3-devel
BuildRequires:	fcgi-devel
BuildRequires:	git-core
BuildRequires:	cmake
# The cmake RPM macro uses the Unix Makefiles generator.
# basesystem-build has gcc and clang, not make.
BuildRequires:	make
BuildRequires:	keyutils-devel
BuildRequires:	libaio-devel
BuildRequires:	libibverbs-devel
BuildRequires:	rdmacm-devel
BuildRequires:	pkgconfig(ncurses)
BuildRequires:	pkgconfig(cunit)
BuildRequires:	pkgconfig(liblz4)
BuildRequires:	pkgconfig(liboath)
BuildRequires:	pkgconfig(atomic_ops)
BuildRequires:	pkgconfig(fuse3)
BuildRequires:	pkgconfig(fuse)
BuildRequires:	pkgconfig(libzstd)
BuildRequires:	pkgconfig(openssl)
BuildRequires:	pkgconfig(zlib)
# Boost.Iostreams 1.93's CMake config find_dependency()s BZip2 and links -llzma.
BuildRequires:	pkgconfig(bzip2)
BuildRequires:	pkgconfig(liblzma)
BuildRequires:	pkgconfig(blkid)
BuildRequires:	pkgconfig(expat)
BuildRequires:	pkgconfig(fuse3)
BuildRequires:	pkgconfig(libcurl)
BuildRequires:	pkgconfig(libedit)
BuildRequires:	pkgconfig(lttng-ust)
BuildRequires:	pkgconfig(nss)
BuildRequires:	pkgconfig(uuid)
BuildRequires:	pkgconfig(leveldb)
BuildRequires:	pkgconfig(libudev)
BuildRequires:	pkgconfig(systemd)
BuildRequires:	pkgconfig(python3)
BuildRequires:	pkgconfig(librabbitmq)
BuildRequires:	pkgconfig(ldap)
BuildRequires:	pkgconfig(libcryptsetup)
BuildRequires:	pkgconfig(sqlite3)
BuildRequires:	pkgconfig(icu-uc)
BuildRequires:	pkgconfig(libcap)
# mount.ceph uses libcap-ng, which is not libcap.
BuildRequires:	pkgconfig(libcap-ng)
BuildRequires:	pkgconfig(liburing)
BuildRequires:	pkgconfig(lua)
# RGW POSIX backend requires LMDB.
BuildRequires:	pkgconfig(lmdb)
# Jaeger tracing is on by default and links system Thrift.
# 0.25.0 renames the SONAME to libthrift-0.25.0.so.
BuildRequires:	pkgconfig(thrift) >= 0.25.0
# nasm builds the ISA-L assembly. yasm is not a substitute.
BuildRequires:	nasm
# Bundled ISA-L runs autoreconf. slibtoolize stands in for libtoolize.
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	slibtool
# y2c.py imports yaml while generating the legacy option headers.
BuildRequires:	python%{pyver}dist(pyyaml)
# rbd-nbd requires libnl-genl. XFS support uses libhandle.
# tcmalloc is the default allocator when gperftools is present.
BuildRequires:	pkgconfig(libnl-genl-3.0)
BuildRequires:	xfsprogs-devel
BuildRequires:	pkgconfig(libtcmalloc)
BuildRequires:	python-setuptools
BuildRequires:	python-cython
BuildRequires:	python-virtualenv
BuildRequires:	python-nose
BuildRequires:	python-requests
BuildRequires:	python-sphinx
BuildRequires:	python-pip
BuildRequires:	snappy-devel
BuildRequires:	yasm
BuildRequires:	gperf
Obsoletes: %mklibname erasure 1
Requires:	logrotate

%libpackage os_tp 1
%libpackage osd_tp 1
%libpackage rados_tp 2
%libpackage rbd_tp 1
%libpackage bluestore_tp 1
%libpackage mgr_op_tp 1
%libpackage rgw_op_tp 2
%libpackage rgw_rados_tp 2

%description
Ceph is a distributed network file system designed to provide excellent
performance, reliability, and scalability.

%package fuse
Summary:	Ceph fuse-based client
Group:		System/Base
Requires:	%{name} = %{EVRD}

%description fuse
FUSE based client for Ceph distributed network file system

%package radosgw
Summary:	Rados REST gateway
Group:		System/Base

%description radosgw
radosgw is an S3 and Swift HTTP gateway for the RADOS object store.

%package -n %{libcephfs}
Summary:	Ceph distributed file system client library
Group:		System/Libraries
License:	LGPLv2

%description -n %{libcephfs}
Ceph is a distributed network file system designed to provide excellent
performance, reliability, and scalability. This is a shared library
allowing applications to access a Ceph distributed file system via a
POSIX-like interface.

%package -n %{libcls}
Summary:	Ceph distributed file system client library
Group:		System/Libraries
License:	LGPLv2

%description -n %{libcls}
Ceph is a distributed network file system designed to provide excellent
performance, reliability, and scalability. This is a shared library
allowing applications to access a Ceph distributed file system via a
POSIX-like interface.

%package -n %{librados}
Summary:	RADOS distributed object store client library
Group:		System/Libraries
License:	LGPLv2

%description -n %{librados}
RADOS is a reliable, autonomic distributed object storage cluster
developed as part of the Ceph distributed storage system. This is a
shared library allowing applications to access the distributed object
store using a simple file-like interface.

%package -n %{libradosstriper}
Summary:        RADOS distributed object store client library
Group:          System/Libraries
License:        LGPLv2

%description -n %{libradosstriper}
RADOS is a reliable, autonomic distributed object storage cluster
developed as part of the Ceph distributed storage system. This is a
shared library allowing applications to access the distributed object
store using a simple file-like interface.

%package -n %{librbd}
Summary:	RADOS block device client library
Group:		System/Libraries
License:	LGPLv2

%description -n %{librbd}
RBD is a block device striped across multiple distributed objects in
RADOS, a reliable, autonomic distributed object storage cluster
developed as part of the Ceph distributed storage system. This is a
shared library allowing applications to manage these block devices.

%package -n %{librgw}
Summary:        RADOS gateway client library
Group:          System/Libraries
License:        LGPLv2

%description -n %{librgw}
This package provides a library implementation of the RADOS gateway
(distributed object store with S3 and Swift personalities).

%package -n %{devname}
Summary:	Ceph headers
Group:		Development/C
License:	LGPLv2
Provides:	%{name}-devel
Requires:	%{libcephfs} = %{EVRD}
Requires:	%{libcls} = %{EVRD}
Requires:	%{librados} = %{EVRD}
Requires:	%{librbd} = %{EVRD}
Requires:	%{libradosstriper} = %{EVRD}
Requires:	%{librgw} = %{EVRD}

%description -n %{devname}
This package contains libraries and headers needed to develop programs
that use Ceph.

%package -n python-ceph
Summary:	Python libraries for the Ceph distributed filesystem
Group:		System/Libraries
License:	LGPLv2

%description -n python-ceph
This package contains Python libraries for interacting with Cephs RADOS
object storage.

%prep
%setup -q
%autopatch -p1

%build
# (tpg) try to reduce memory when building on arm
%ifarch %{armx}
%global optflags %optflags --param ggc-min-expand=20 --param ggc-min-heapsize=32768
%endif

# Decrease debuginfo verbosity to reduce memory consumption even more
%global optflags `echo %optflags | sed -e 's/-gdwarf-4 /-g1 /'`

export CC=gcc
export CXX=g++
# ISA-L's autoreconf needs slibtool's LT_INIT, which is not in the
# default aclocal directory.
export LIBTOOLIZE=slibtoolize
export ACLOCAL_PATH="/usr/share/slibtool${ACLOCAL_PATH:+:$ACLOCAL_PATH}"
# Arrow falls back to downloading its pinned xsimd when the system copy
# is missing or too new. Point it at the vendored 13.0.0 tarball.
export ARROW_XSIMD_URL="%{SOURCE2}"
# ld.bfd does not look next to a linked shared library for its DT_NEEDED
# entries. The cython modules link libcephfs and librados, then fail to
# find libceph-common.so.2 in the build tree (684174).
export LDFLAGS="${LDFLAGS:-%{build_ldflags}} -Wl,-rpath-link,$(pwd)/build/lib"

# Dashboard frontend is already built in the dist tarball (no network
# here). NVMe-oF monitor client needs gRPC, which cooker does not ship.
# QAT/UADK default on in 22 and build bundled copies; leave them off.
# cephadm must not pip-install its dependencies during the build.
# Cooker ships Babeltrace 2 (CLI and plugins only). rbd-replay-prep
# needs the Babeltrace 1 library, so leave that tool off.
# Catch2 unit tests clone Catch2 at configure time. LanceDB's RGW
# backend builds with cargo, which needs the network.
# WITH_PYTHON3 is a version string in 22. "3" selects the current Python 3.
%cmake \
	-DBUILD_SHARED_LIBS:BOOL=ON \
	-DWITH_OCF=ON -DWITH_NSS=ON -DWITH_PYTHON3=3 -DWITH_DEBUG=ON \
	-DWITH_CEPHFS:BOOL=ON \
	-DWITH_SYSTEMD:BOOL=ON \
	-DWITH_SYSTEM_BOOST:BOOL=ON \
	-DWITH_SYSTEM_LIBURING:BOOL=ON \
	-DWITH_MGR_DASHBOARD_FRONTEND:BOOL=OFF \
	-DWITH_NVMEOF_GATEWAY_MONITOR_CLIENT:BOOL=OFF \
	-DWITH_QATLIB:BOOL=OFF \
	-DWITH_QATZIP:BOOL=OFF \
	-DWITH_UADK:BOOL=OFF \
	-DWITH_BABELTRACE:BOOL=OFF \
	-DWITH_CATCH2:BOOL=OFF \
	-DWITH_RADOSGW_LANCEDB:BOOL=OFF \
	-DCEPHADM_BUNDLED_DEPENDENCIES=none
# Several libraries include the generated legacy option headers without a
# cmake edge, so a parallel build compiles them before y2c.py runs.
%make legacy-option-headers
%make

%install
%makeinstall_std -C build

# Ceph 22 installs units directly into /usr/lib/systemd/system.
mv %{buildroot}%{_prefix}/etc %{buildroot}

# ceph-create-keys is installed to prefix/sbin, not CMAKE_INSTALL_SBINDIR.
if [ "/usr/sbin/ceph-create-keys" != "%{_sbindir}/ceph-create-keys" ]; then
	mv %{buildroot}/usr/sbin/ceph-create-keys %{buildroot}%{_sbindir}/ceph-create-keys
fi

rm -f %{buildroot}%{_docdir}/ceph/sample.ceph.conf
install -m 0644 -D src/logrotate.conf %{buildroot}%{_sysconfdir}/logrotate.d/ceph
# The log directory is not created by the install, and rpm rejects a %dir that is missing.
mkdir -p %{buildroot}%{_localstatedir}/log/ceph

# udev rules
mkdir -p %{buildroot}%{_udevrulesdir}
install -m 0644 -D udev/*.rules %{buildroot}%{_udevrulesdir}/

# Probably not needed with systemd...
rm -rf %{buildroot}%{_sysconfdir}/init.d

# Tests that shouldn't be required post-install
# and that drag in a slew of dependencies...
rm -f %{buildroot}%{_bindir}/dmclock-*tests \
	%{buildroot}%{_bindir}/ceph_test_* \
	%{buildroot}%{_bindir}/ceph_multi_stress_watch \
	%{buildroot}%{_bindir}/ceph_perf_local \
	%{buildroot}%{_bindir}/ceph_perf_msgr_client \
	%{buildroot}%{_bindir}/ceph_perf_msgr_server \
	%{buildroot}%{_bindir}/ceph_perf_objectstore

# pip installs the cython extensions. An empty sitearch glob fails the
# build, and a copy left under /usr/local is unpackaged.
py_sitearch="%{buildroot}%{python3_sitearch}"
mkdir -p "$py_sitearch"
for mod in rados rbd cephfs rgw; do
	found=$(find "$py_sitearch" -name "${mod}.cpython-*.so" -print -quit)
	if [ -z "$found" ]; then
		found=$(find "%{buildroot}" -name "${mod}.cpython-*.so" -print -quit)
	fi
	if [ -z "$found" ]; then
		echo "python module ${mod} was not installed" >&2
		exit 1
	fi
	dest=$(dirname "$found")
	if [ "$dest" != "$py_sitearch" ]; then
		mv "$found" "$py_sitearch"/
		find "$dest" -maxdepth 1 -type d -name "${mod}-*.dist-info" -exec mv {} "$py_sitearch"/ \;
	fi
done

%files
%doc README.md COPYING
%{_sysconfdir}/bash_completion.d/ceph
%{_sysconfdir}/bash_completion.d/rados
%{_sysconfdir}/bash_completion.d/rbd
%{_udevrulesdir}/*.rules
%{_unitdir}/*.service
%{_unitdir}/*.target
%{_bindir}/ceph-objectstore-tool
%{_bindir}/cephfs-table-tool
%{_bindir}/rbd-replay
%{_bindir}/rbd-replay-many
%{_bindir}/ceph
%{_bindir}/cephfs-data-scan
%{_bindir}/cephfs-journal-tool
%{_bindir}/ceph-conf
%{_bindir}/ceph-clsinfo
%{_bindir}/crushtool
%{_bindir}/monmaptool
%{_bindir}/osdmaptool
%{_bindir}/ceph-authtool
%{_bindir}/ceph-syn
%{_bindir}/ceph-run
%{_bindir}/ceph-mon
%{_bindir}/ceph-mds
%{_bindir}/ceph-osd
%{_bindir}/ceph-bluestore-tool
%{_bindir}/ceph-client-debug
%{_bindir}/ceph-kvstore-tool
%{_bindir}/ceph-mgr
%{_datadir}/ceph/mgr
%{_bindir}/ceph-monstore-tool
%{_bindir}/ceph_bench_log
%{_bindir}/ceph_erasure_code_benchmark
%{_bindir}/ceph-erasure-code-tool
%{_bindir}/ceph_ec_consistency_checker
%{_bindir}/ceph-dedup-daemon
%{_bindir}/ceph-dedup-tool
%{_bindir}/cephfs-tool
%{_bindir}/ceph_objectstore_bench
%{_bindir}/ceph_omapbench
%{_bindir}/ceph_psim
%{_bindir}/ceph_rgw_jsonparser
%{_bindir}/ceph_rgw_multiparser
%{_bindir}/ceph_scratchtool
%{_bindir}/ceph_scratchtoolpp
%{_bindir}/ceph-rbdnamer
%{_bindir}/ceph-exporter
%{_bindir}/ceph-crash
%{_bindir}/cephfs-top
%{_bindir}/cephfs-mirror
%{_bindir}/ceph-immutable-object-cache
%{_bindir}/crushdiff
%{_bindir}/ceph-diff-sorted
%{_bindir}/librados-config
%{_bindir}/rados
%{_bindir}/radosgw-object-expirer
%{_bindir}/radosgw-token
%{_bindir}/rbd
%{_bindir}/rbd-mirror
%{_bindir}/rbd-nbd
%{_bindir}/rbdmap
%{_bindir}/ceph-debugpack
%{_bindir}/ceph-coverage
%{_bindir}/ceph-dencoder
%{_bindir}/ceph-post-file
%{_bindir}/rgw-gap-list
%{_bindir}/rgw-orphan-list
%{_bindir}/rgw-policy-check
%{_bindir}/rgw-policy-test
%{_bindir}/rgw-restore-bucket-index
%{_sbindir}/mount.ceph
%{_sbindir}/ceph-create-keys
%{_sbindir}/cephadm
%{_sbindir}/ceph-volume
%{_sbindir}/ceph-volume-systemd
%{_sbindir}/ceph-node-proxy
%{_sbindir}/libcephfsd
%{_libexecdir}/cephadm_invoker.py
%{_libexecdir}/ceph
%dir %{_libdir}/ceph
%{_libdir}/ceph/ceph-monstore-update-crush.sh
%config(noreplace) %{_sysconfdir}/logrotate.d/ceph
%dir %{_localstatedir}/log/ceph
%{_datadir}/ceph/id_rsa_drop.ceph.com
%{_datadir}/ceph/id_rsa_drop.ceph.com.pub
%{_datadir}/ceph/known_hosts_drop.ceph.com
%dir %{_libdir}/ceph/compressor
%{_libdir}/ceph/compressor/*.so*
%{_libdir}/ceph/crypto
%{_libdir}/ceph/erasure-code
%{_libdir}/ceph/extblkdev
%{_libdir}/ceph/librbd
%{_libdir}/ceph/denc
%{_libdir}/ceph/libceph-common.so*
%{_prefix}/lib/ocf/resource.d/ceph/rbd
%_mandir/man8/ceph-authtool.8*
%_mandir/man8/ceph-clsinfo.8*
%_mandir/man8/ceph-conf.8*
%_mandir/man8/ceph-create-keys.8*
%_mandir/man8/ceph-debugpack.8*
%_mandir/man8/ceph-dencoder.8*
%_mandir/man8/ceph-mds.8*
%_mandir/man8/cephadm.8*
%_mandir/man8/ceph-volume.8*
%_mandir/man8/ceph-volume-systemd.8*
%_mandir/man8/cephfs-top.8*
%_mandir/man8/cephfs-mirror.8*
%_mandir/man8/ceph-immutable-object-cache.8*
%_mandir/man8/ceph-bluestore-tool.8*
%_mandir/man8/ceph-kvstore-tool.8*
%_mandir/man8/crushdiff.8*
%_mandir/man8/ceph-diff-sorted.8*
%_mandir/man8/rgw-gap-list.8*
%_mandir/man8/rgw-orphan-list.8*
%_mandir/man8/rgw-policy-check.8*
%_mandir/man8/rgw-policy-test.8*
%_mandir/man8/rgw-restore-bucket-index.8*
%_mandir/man8/ceph-mon.8*
%_mandir/man8/ceph-osd.8*
%_mandir/man8/ceph-post-file.8*
%_mandir/man8/ceph-rbdnamer.8*
%_mandir/man8/ceph-run.8*
%_mandir/man8/ceph-syn.8*
%_mandir/man8/ceph.8*
%_mandir/man8/crushtool.8*
%_mandir/man8/librados-config.8*
%_mandir/man8/monmaptool.8*
%_mandir/man8/mount.ceph.8*
%_mandir/man8/osdmaptool.8*
%_mandir/man8/rados.8*
%_mandir/man8/rbd-mirror.8*
%_mandir/man8/rbd-nbd.8*
%_mandir/man8/rbd-replay-many.8*
%_mandir/man8/rbd-replay-prep.8*
%_mandir/man8/rbd-replay.8*
%_mandir/man8/rbd.8*
%_mandir/man8/rbdmap.8*

%files fuse
%{_bindir}/ceph-fuse
%{_bindir}/rbd-fuse
%_mandir/man8/ceph-fuse.8*
%_mandir/man8/rbd-fuse.8*
%_mandir/man8/mount.fuse.ceph.8*
%{_sbindir}/mount.fuse.ceph

%files radosgw
%{_bindir}/radosgw
%{_bindir}/radosgw-admin
%{_bindir}/radosgw-es
%{_bindir}/rgw-export-bucket-usage
%{_bindir}/rgw-format-bucket-usage
%{_bindir}/rgw-gap-list-comparator
%{_bindir}/rgw-standalone
%{_bindir}/rgw-standalone-admin
%_mandir/man8/radosgw-admin.8*
%_mandir/man8/radosgw.8*
#% {_sbindir}/rcceph-radosgw
%{_sysconfdir}/bash_completion.d/radosgw-admin

%files -n %{libcls}
%{_libdir}/rados-classes

%files -n %{librados}
%{_libdir}/librados.so.%{maj2}*
%{_libdir}/libcephsqlite.so*

%files -n %{libradosstriper}
%{_libdir}/libradosstriper.so.%{major}*

%files -n %{librbd}
%{_libdir}/librbd.so.%{major}*

%files -n %{libcephfs}
%{_libdir}/libcephfs.so.%{maj2}*
%{_libdir}/libcephfs_proxy.so.%{maj2}*

%files -n %{librgw}
%{_libdir}/librgw.so.%{maj2}*

%files -n %{devname}
%dir %{_docdir}/ceph
%dir %{_includedir}/cephfs
%{_includedir}/cephfs/*
%dir %{_includedir}/rados
%{_includedir}/rados/*
%dir %{_includedir}/radosstriper
%{_includedir}/radosstriper/*
%dir %{_includedir}/rbd
%{_includedir}/rbd/*
%{_libdir}/libcephfs.so
%{_libdir}/libcephfs_proxy.so
%{_includedir}/libcephsqlite.h
%{_libdir}/pkgconfig/cephfs.pc
%{_libdir}/librbd.so
%{_libdir}/librados.so
%{_libdir}/libradosstriper.so
%{_libdir}/librgw.so
%{_libdir}/libos_tp.so
%{_libdir}/libosd_tp.so
%{_libdir}/librados_tp.so
%{_libdir}/librbd_tp.so
%{_libdir}/libbluestore_tp.so
%{_libdir}/libmgr_op_tp.so
%{_libdir}/librgw_op_tp.so
%{_libdir}/librgw_rados_tp.so

%files -n python-ceph
%{python3_sitelib}/*
%{python3_sitearch}/*
