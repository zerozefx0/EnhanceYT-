# brew tap biolend83/enhanceyt https://github.com/biolend83/enhanceyt
# brew trust biolend83/enhanceyt
# brew install --cask enhanceyt
cask "enhanceyt" do
  arch arm: "arm64", intel: "x64"

  version "2.9.0"
  sha256 arm:   "5215ed74f4509dc6b43c1bfed9f752ef9816e991bf13fb0d3716d55da5911c53",
         intel: "ca6d4e4858ffdb883e80dfce6b24a7bb7228dee6dac41d98ee413a8ae4068f15"

  url "https://github.com/biolend83/enhanceyt/releases/download/app-v#{version}/EnhanceYT-#{version}-mac-#{arch}.dmg"
  name "EnhanceYT"
  desc "Private YouTube client with no Google account, no ads and no tracking"
  homepage "https://github.com/biolend83/enhanceyt"

  livecheck do
    url "https://github.com/biolend83/enhanceyt/releases"
    regex(/app-v(\d+(?:\.\d+)+)/i)
    strategy :github_releases
  end

  depends_on macos: ">= :big_sur"

  app "EnhanceYT.app"

  # the app isn't signed by Apple yet: without this macOS says it is damaged
  postflight do
    system_command "/usr/bin/xattr", args: ["-dr", "com.apple.quarantine", "#{appdir}/EnhanceYT.app"], sudo: false
  end

  zap trash: [
    "~/Library/Application Support/EnhanceYT",
    "~/Library/Caches/EnhanceYT",
  ]

  caveats <<~EOS
    EnhanceYT isn't signed by Apple yet. If macOS still refuses to open it,
    right-click the app, choose Open, then Open again.
  EOS
end
