#!/usr/bin/env bash
set -eu
mkdir -p assets
demo=$(mktemp -d "$PWD/demo.XXXXXX")
cd "$demo"
git init -q -b feature/checkout-redesign
git -c user.name=Tester -c user.email=test@example.invalid commit --allow-empty -qm demo
git switch -qc main
git branch --show-current > ../assets/start.txt
git switch - 2> ../assets/first.txt
git branch --show-current > ../assets/back.txt
git switch - 2> ../assets/second.txt
git branch --show-current > ../assets/end.txt
test "$(cat ../assets/back.txt)" = feature/checkout-redesign
test "$(cat ../assets/end.txt)" = main
cat ../assets/{start,first,back,second,end}.txt
