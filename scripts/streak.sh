#!/bin/sh
# Copies the streak card into the repo: GitHub's image proxy times out on the public instance.
set -e
curl -fsS --max-time 60 -o streak-dark.svg 'https://streak-stats.demolab.com/?user=9clg6&date_format=M%20j%5B%2C%20Y%5D&card_width=880&border_radius=10&background=0D1117&border=30363D&stroke=30363D&ring=FB923C&fire=FB923C&currStreakNum=F0F6FC&sideNums=F0F6FC&currStreakLabel=FB923C&sideLabels=9198A1&dates=7D8590'
curl -fsS --max-time 60 -o streak-light.svg 'https://streak-stats.demolab.com/?user=9clg6&date_format=M%20j%5B%2C%20Y%5D&card_width=880&border_radius=10&background=FFFFFF&border=D1D9E0&stroke=D1D9E0&ring=EA580C&fire=EA580C&currStreakNum=1F2328&sideNums=1F2328&currStreakLabel=EA580C&sideLabels=59636E&dates=59636E'
