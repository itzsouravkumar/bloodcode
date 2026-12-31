VERSION := 0.0.28
SOURCE_COMMIT := c3b7430d145ebedb7248e0b92a86780d14c8c211
SHA256 := 67037f4b13d6e8eacfd9f320dac2a02f9f6fe393263bed06d02ba281db2d9ee1
SDK := $(CURDIR)/.toolchain/sdk
export PATH := $(SDK):$(PATH)
ifneq ($(wildcard .toolchain/blood/.git),)
export BLOOD_PKG_OFFICIAL_REPO := $(CURDIR)/.toolchain/blood
endif
BLOOD := .toolchain/sdk/blood
LOCAL_BLOOD := "$(SDK)/blood"
RESULTS ?= benchmarks/results/suite.csv
APP := build/Bloodcode.app
BIN := $(APP)/Contents/MacOS/Bloodcode

.PHONY: all setup deps check test lint dev run run-low-memory bench verify package compare smoke snapshot startup sources driver suite idle report reporter operations benchmark-check workloads search-comparison compiler-bench
all: package
setup: $(BLOOD)
$(BLOOD):
	@test "$$(uname -sm)" = "Darwin arm64"
	mkdir -p "$(SDK)"
	curl -fLsS --retry 3 https://github.com/anomalyco/blood/releases/download/v$(VERSION)/blood-$(VERSION)-macos-arm64.tar.gz -o .toolchain/blood.tar.gz
	echo '$(SHA256)  .toolchain/blood.tar.gz' | shasum -a 256 -c -
	tar -xzf .toolchain/blood.tar.gz -C "$(SDK)"
	$(BLOOD) --version

deps: setup
	$(BLOOD) pkg fetch
check: setup
	$(BLOOD) check
test: setup
	$(BLOOD) test
lint: setup
	$(BLOOD) lint
dev: setup
	mkdir -p build
	$(BLOOD) build --dev -o build/bloodcode-dev
package: setup
	mkdir -p $(dir $(BIN))
	cp packaging/Info.plist $(APP)/Contents/
	mkdir -p $(APP)/Contents/Resources
	cp packaging/Bloodcode.icns $(APP)/Contents/Resources/
	if test -d .toolchain/blood; then cp .toolchain/blood/LICENSE .toolchain/blood/THIRD-PARTY-NOTICES.md .toolchain/blood/UNICODE-LICENSE.txt $(APP)/Contents/Resources/; fi
	$(BLOOD) build --release -o $(BIN)
	codesign --force --deep --sign - --options runtime $(APP)
	codesign --verify --strict --deep $(APP)
unquarantine:
	@test -d "$(APP)" || $(MAKE) package
	xattr -dr com.apple.quarantine "$(APP)"
dmg: package
	mkdir -p build/dmg
	rm -rf build/dmg/Bloodcode
	cp -R $(APP) build/dmg/
	ln -s /Applications build/dmg/Applications
	cp packaging/INSTALL.txt build/dmg/
	hdiutil create -volname Bloodcode -srcfolder build/dmg -ov -format UDZO build/Bloodcode-macos-arm64.dmg
	codesign --force --sign - build/Bloodcode-macos-arm64.dmg
	mkdir -p docs/downloads
	cp build/Bloodcode-macos-arm64.dmg docs/downloads/
	$(MAKE) sha
run: package
	$(BIN) .
run-low-memory: export BLOOD_JOBS := 2
run-low-memory: package
	$(BIN) .
bench: package
	$(BIN) --bench .
startup: package
	$(BIN) --startup
snapshot: package
	$(BIN) --snapshot build/editor.png
smoke: package
	$(BIN) --smoke
sources: setup
	@test -d .toolchain/blood/.git || git clone --depth 1 --branch v$(VERSION) https://github.com/anomalyco/blood.git .toolchain/blood
	@test "$$(git -C .toolchain/blood rev-parse HEAD)" = "$(SOURCE_COMMIT)"
driver: setup
	mkdir -p build
	cd benchmarks && $(LOCAL_BLOOD) build --release -o ../build/compare
reporter: setup
	mkdir -p build
	cd benchmarks/report && $(LOCAL_BLOOD) build --release -o ../../build/report
report: reporter
	./build/report "$(RESULTS)"
compare: package driver
	./build/compare --full 2> build/measurements.csv
	cat build/measurements.csv
suite: sources package driver reporter
	./build/compare --suite 2> build/suite.csv
	./build/report build/suite.csv
idle: package driver
	./build/compare --idle 2> build/idle.csv
	cat build/idle.csv
compiler-bench: deps driver
	./build/compare --compiler 2> build/compile.csv
	cat build/compile.csv
workloads: sources
	mkdir -p build
	$(BLOOD) build editorperf.main --release -o build/workloads
operations: workloads reporter
	./build/workloads 2> build/operations.csv
	./build/report --operations
search-comparison: workloads
	./build/workloads --search 2> build/search.csv
	cat build/search.csv
benchmark-check: setup
	cd benchmarks && $(LOCAL_BLOOD) check && $(LOCAL_BLOOD) lint
	cd benchmarks/report && $(LOCAL_BLOOD) check && $(LOCAL_BLOOD) lint && $(LOCAL_BLOOD) test
verify: check test lint benchmark-check smoke

.PHONY: linux website charts memory-bench index-bench paired-bench
linux: setup
	mkdir -p build/Bloodcode/lib build/Bloodcode/notices
	$(BLOOD) build --release -o build/Bloodcode/bloodcode
	cp /usr/local/lib/libwgpu_native.so build/Bloodcode/lib/
	patchelf --set-rpath '$$ORIGIN/lib' build/Bloodcode/bloodcode
	ldd build/Bloodcode/bloodcode | grep 'Bloodcode/lib/libwgpu_native.so'
	cp packaging/wgpu-native-MIT .toolchain/blood/LICENSE .toolchain/blood/THIRD-PARTY-NOTICES.md .toolchain/blood/UNICODE-LICENSE.txt build/Bloodcode/notices/
	cp packaging/INSTALL.txt build/Bloodcode/
linux-package: linux
	mkdir -p docs/downloads
	tar czf docs/downloads/Bloodcode-linux-arm64.tar.gz -C build Bloodcode
	$(MAKE) sha
sha:
	cd docs/downloads && if command -v shasum >/dev/null; then shasum -a 256 $$(ls Bloodcode-*.dmg Bloodcode-*.tar.gz 2>/dev/null); else sha256sum $$(ls Bloodcode-*.dmg Bloodcode-*.tar.gz 2>/dev/null); fi > SHA256SUMS.txt
website: setup charts
	mkdir -p build docs/assets
	cd site && $(LOCAL_BLOOD) pkg fetch && $(LOCAL_BLOOD) check && $(LOCAL_BLOOD) lint && $(LOCAL_BLOOD) test && $(LOCAL_BLOOD) build --release -o ../build/site
	./build/site
	cp docs/index.html docs/preview.html
charts: reporter
	./build/report --launch
	./build/report --performance
	./build/report --interaction
	./build/report --paired
	./build/report --updated-launch
	./build/report --updated-interaction
memory-bench: deps driver
	./build/compare --memory 2> build/workers.csv
paired-bench: workloads
	./build/workloads --paired 2> build/paired.csv
index-bench: workloads
	./build/workloads --index 2> build/index.csv
