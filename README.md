# Cluster 動画修正＆圧縮ツール（ClusterVideoFixer）

clusterのワールドで動画を流すときのトラブルを減らすための、Windows用の小さなツールです。

## できること
- 複数の動画を1本につなげる
- 動画の「負のタイムスタンプ」を直す（再生が止まったり落ちたりする原因になります）
- CCK の VideoPlayer で使えるよう、100MB以内（目安95MB）に自動で圧縮する

## 使い方（Pythonで動かす場合）
1. Python 3 を入れる
2. ffmpeg を入れて、`ffmpeg.exe` をこのフォルダに置く（またはPATHを通す）
3. `python cluster_video_fixer.py` で起動する

## exeを作る場合
`ffmpeg.exe` をこのフォルダに置いてから `build.bat` を実行すると、`dist\ClusterVideoFixer.exe` ができます（PyInstallerを使います）。

## ffmpegについて
ffmpeg は別のプロジェクトのソフトなので、このリポジトリには入れていません。公式サイト https://ffmpeg.org/ から入手してください。

## 作った人
Guild Origin（https://guildorigin.jp/）