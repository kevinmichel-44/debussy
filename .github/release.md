## Install

**macOS 15 or later, Apple chip:** open the `.dmg` and drag Debussy to Applications. The app is not signed by an Apple account, so macOS
blocks the first start. Allow it once with `xattr -dr com.apple.quarantine /Applications/Debussy.app`, or in System Settings > Privacy &
Security > Open Anyway.

**Ubuntu and Debian:** `sudo apt install ./debussy_*_all.deb`

The `claude` command must be installed. `gh` is optional and gives the state of pull requests.

Debussy was called cc-home. Your settings and costs are kept. On Ubuntu and Debian, the package replaces the old one. On macOS, move the old
`cc-home.app` to the trash.

Debussy is an independent project: Anthropic does not sponsor, endorse or maintain it. Claude is a trademark of Anthropic.
