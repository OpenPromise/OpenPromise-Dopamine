# 桦中科技（Dopamine 3.x 私有二开）

基于 [OpenPromise/OpenPromise-Dopamine](https://github.com/OpenPromise/OpenPromise-Dopamine) 的 `3.x` 分支
（提交 `5b1d2c1c3bf54dd8e3641d29c60cd3a0c13cde88`，对应 Dopamine 3.0.13）。

这是本机自用的品牌精简版。越狱核心、初始化、包管理器和设备适配逻辑沿用上游；
仅修改软件显示名、图标/顶部字标和界面内容。上游 Dopamine 使用 MIT 许可，原文见
`LICENSE.md`。内部 target、可执行文件名和 Bundle ID 保留 `Dopamine` / `com.opa334.Dopamine`
不变，以保持越狱流程、权限和更新兼容。

## 已做改动

- 软件显示名：`桦中科技`（`Application/Dopamine/Info.plist` 的 `CFBundleDisplayName`）。
- 主屏图标：全部 5 个 `AppIcon*.appiconset`（主图标和备用图标）都由
  `branding/huazhong-icon-source.jpg` 重新生成；设置页不再提供切换主题/图标的入口。
  每个 set 已补全 `1024x1024` 的 App Store 槽位；PNG 为不透明 RGB，尺寸与 Contents.json 一致。
- 顶部露出：`Dopamine.imageset` 的三档 PNG 已换成白色的“桦中科技”字标；
  `branding/wordmark-preview.jpg` 是放在深色背景上的预览。
- 主界面精简：
  - 去掉标题下面的版本/作者署名文字；
  - 去掉“关于 / Credits”入口；
  - 去掉上游更新提示和更新入口，主界面只保留“设置 / 重启 SpringBoard / 重启用户空间 /
    越狱（或已越狱状态）”这些核心操作。
- 设置页精简：
  - 保留漏洞利用选项、插件注入、App JIT、Jetsam、移除越狱以及操作按钮；
  - 去掉“详细日志”“iDownload（开发者终端）”、主题/图标切换、开机 Logo 自定义入口；
  - 设置页顶部标题改为跟随当前语言的“设置”。
- 所有 `*.lproj/Localizable.strings` 的**值**中出现的 Dopamine 品牌文字改成“桦中科技”；
  键名和代码里需要保持兼容的包名、路径、错误类型等未改。
- 重新生成品牌资源的脚本：`scripts/rebrand_huazhong_assets.py`（需要 Pillow）。
  原始图片保存在 `branding/huazhong-icon-source.jpg`（SHA-256
  `3ac77230967d979b043c7194352bd814a90278d63eb7b5ef35e8593711a3d9c0`）。

未删除也不应删除：越狱漏洞、BaseBin、引导环境、依赖包、许可证和内部 `Dopamine`
标识。这些是运行所必需的内容，不属于“累赘文字”。

## Mac 编译

下面的步骤来自仓库的 `.github/workflows/main.yml`，需要 macOS + Xcode 和命令
行工具。这边没有 Mac，未实际编译验证；请在 Mac 上执行：

1. 把本分支源码带到 Mac（或 `git clone` 上游后在 Mac 上应用本仓库的补丁）。
2. 初始化子模块（本 Windows 克隆没有初始化子模块）：

   ```bash
   git submodule update --init --recursive
   ```

3. 安装构建依赖（可按上游 CI 做）：
   - Xcode（最新稳定版）和命令行工具；
   - `brew install make libarchive dpkg`，使用 GNU make（macOS 上通常命令名是 `gmake`）；
     `dpkg` 提供构建 deb 包所需的 `dpkg-deb`；
   - BaseBin 需要 ad-hoc 签名。实测在 Xcode 27.2 / iPhoneOS 27.2 SDK 生成的
     ChOma Mach-O 上，Homebrew 和 Procursus 官方发布的
     `ldid 2.1.5-procursus8` 都会 `Segmentation fault: 11`（exit 139）；macOS
     自带的 `/usr/bin/codesign --force --sign - --timestamp=none --platform ios`
     则实测成功（返回 0）。仓库提供了只实现 Dopamine 所用 ldid 参数的适配脚本，
     用 `codesign` 替代构建期的 ldid：

     ```bash
     install -m 755 scripts/ldid-codesign-shim "$HOME/bin/ldid"
     export PATH="$HOME/bin:$PATH"
     hash -r
     ```

     `$HOME/bin` 必须排在 `/opt/homebrew/bin` 前面。该适配脚本处理
     `-Cadhoc`、`-s`、`-S<entitlements.plist>`，并对 App bundle 保留已注入的
     entitlements。它只用于本仓库的构建步骤；最终 IPA 的 Apple 账户签名仍由
     Sideloadly / Impactor / Lightning Signer 完成。
   - 准备 Theos + iPhoneOS16.5.sdk。不要使用自动安装脚本里的 Homebrew ldid 步骤
     （会和已装 `ldid-procursus` 冲突）；按上游 CI 的实质步骤手动克隆即可：

     ```bash
     export THEOS="$PWD/theos"
     git clone --recursive https://github.com/theos/theos.git "$THEOS"
     mkdir -p "$THEOS/sdks"
     curl -fL -o "$THEOS/sdks/iPhoneOS16.5.sdk.tar.xz" \
       https://github.com/theos/sdks/releases/latest/download/iPhoneOS16.5.sdk.tar.xz
     tar -xJf "$THEOS/sdks/iPhoneOS16.5.sdk.tar.xz" -C "$THEOS/sdks"
     rm "$THEOS/sdks/iPhoneOS16.5.sdk.tar.xz"
     ls "$THEOS/makefiles/common.mk"
     ```
   - 如后续步骤提示缺少 GNU 工具，再补装 `brew install findutils gnu-sed coreutils`
     并把相应 `libexec/gnubin` 目录加到 PATH；
   - 生成 `basebin.tc` 还需 `trustcache`。上游 CI 从源码构建到
     `/opt/procursus/bin/`；本机可直接装到已排在 PATH 前面的 `$HOME/bin`：

     ```bash
     git clone https://github.com/CRKatri/trustcache.git "$HOME/trustcache-src"
     cd "$HOME/trustcache-src"
     export CFLAGS="$CFLAGS -I$(brew --prefix openssl)/include -arch arm64"
     export LDFLAGS="$LDFLAGS -L$(brew --prefix openssl)/lib -arch arm64"
     gmake OPENSSL=1
     install -m 755 trustcache "$HOME/bin/trustcache"
     cd -
     unset CFLAGS LDFLAGS
     ```

     如果提示找不到 OpenSSL 头文件，先执行 `brew install openssl`。
     **务必执行 `unset CFLAGS LDFLAGS`**：这两个变量只用于 trustcache，留在当前
     shell 会污染 Theos 的交叉编译参数，表现为 `lipo: same architectures (arm64e)
     found`。受污染的 rootlesshooks 需要先 `gmake -C BaseBin/rootlesshooks clean`
     再重编。
   - 进入 `Application/Dopamine/Resources` 执行 `./download_bootstraps.sh`。
4. 构建：

   ```bash
   export THEOS="$PWD/theos"
   gmake -j"$(sysctl -n hw.logicalcpu)" OPENSSL=1
   gmake -j"$(sysctl -n hw.logicalcpu)" NIGHTLY=1
   ```

   上游 CI 的产物在 `Application/Dopamine.ipa`。若只想快速看 App 资源，可在 Xcode
   打开 `Application/Dopamine.xcodeproj`，选择 `Dopamine` scheme 编译到无签名 IPA；
   完整可安装的越狱包仍应按上游 CI 构建 BaseBin/Packages/Standalone。

5. 生成后的 IPA 仍是未签名包，需要用你自己的 Apple 账户证书/描述文件签名后安装。
   之前我们已经做过 Impactor 2.7.3 二开的 `Lightning Signer`，可继续用于签名。

## 指定手机离线资源（iPhone10,2 / iOS 16.7.16 / 20H392）

本次按当前 USB 连接手机固定预置，不再在越狱时联网获取 Bootstrap 或内核：

- 手机：`iPhone10,2`（iPhone 8 Plus，`d21ap`）；
- 系统：`iOS 16.7.16`，构建号 `20H392`。
- App 包内需要以下三个资源（由 Xcode 的 Resources 阶段复制到 `.app` 根部）：
  - `bootstrap_1800.tar.zst`：Procursus 通用 rootless bootstrap；
  - `bootstrap_1900.tar.zst`：Procursus 通用 rootless bootstrap；
  - `kernelcache`：来自 Apple 官方 `iPhone_5.5_P3_16.7.16_20H392_Restore.ipsw`
    的 `kernelcache.release.iphone10`，设备匹配 `d21ap`，资源文件名必须就是 `kernelcache`。
- `BuildManifest.plist` 的该机型没有 `Ap,SecurePageTableMonitor` 或
  `Ap,TrustedExecutionMonitor`，所以此机不需要内置 `sptm.img4` / `txm.img4`。
- 校验值见 `Application/Dopamine/Resources/offline-iphone10-2-16.7.16.sha256`。
  在 Resources 目录执行 `shasum -a 256 -c offline-iphone10-2-16.7.16.sha256`。
- 这三个文件已在当前 Windows 工作区准备完毕；`git` 按 `Resources/.gitignore`
  忽略它们，分发源码时需连同二进制资源包一起复制，不要只 `git clone`。

在 Mac 上重新编译前可在 `Application/Dopamine/Resources` 检查三个文件（运行
`download_bootstraps.sh` 会按固定 SHA-256 校验并补齐两个 Bootstrap），然后从
仓库根目录执行 `gmake -j"$(sysctl -n hw.logicalcpu)" NIGHTLY=1`。重新安装前必须
重新签名 IPA。构建后建议解压 IPA 检查 `Payload/Dopamine.app/` 根部存在
`bootstrap_1800.tar.zst`、`bootstrap_1900.tar.zst`、`kernelcache`。

这套资源只对上述机型、系统和构建号保证匹配。换到其它机型或升级系统后，应重新
获取对应的 `kernelcache`，不能沿用 iPhone10,2 / 16.7.16 的内核。

## 验证范围

### Xcode 27 兼容性

在 Xcode 27.2 / iPhoneOS 27.2 SDK 上，MachOMerger 的旧 Swift 包最低版本
`iOS 14.0` 已低于 SDK 支持范围（15.0–27.2.x）。已把
`BaseBin/MachOMerger/Makefile` 的 target 改为 `arm64-apple-ios15.0`，并把
`BaseBin/MachOMerger/Package.swift` 的 platforms 改为 `.iOS(.v15)`。
如果之前编译失败过，先清 MachOMerger 的构建缓存再重试：

```bash
gmake -C BaseBin/MachOMerger clean
gmake -j"$(sysctl -n hw.logicalcpu)" OPENSSL=1
```

在 iPhoneOS 27.2 SDK 中，`<mach-o/loader.h>` 已间接提供 `struct relocation_info`，
而 `weightBufs` 的私有 `aneProgram.h` 又定义了同名结构体，导致 arm64 exploit
编译时重定义。已把该私有结构改为 `wb_relocation_info`（只影响 weightBufs 的
私有布局，字段不变）。

已完成（Windows 静态/资源级验证）：

- `Info.plist` 可解析，`CFBundleDisplayName` 为“桦中科技”；
- 主 AppIcon 与 4 个备用图标集的 JSON 与 16 张 PNG 都存在，尺寸匹配，RGB 无 alpha；
- 原始品牌图片来源哈希一致，新图标和字标已人工查看；
- 修改过的 Objective-C 文件做了符号/括号/引用检查；无 Mac，所以**没有执行 Xcode
  编译、链接或真机越狱验证**。

真机/越狱测试必须在你 Mac 编译出 IPA 并签名安装后进行；不要用本仓库源码页面的文字
代替上游 README 或 LICENSE。
