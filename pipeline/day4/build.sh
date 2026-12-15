cd /home/claude/build/day4; rm -f out/a.mp4 out/b.mp4
python3 render.py part 0 198 out/a.mp4 & python3 render.py part 198 396 out/b.mp4 & wait
printf "file 'a.mp4'\nfile 'b.mp4'\n" > out/l.txt; ffmpeg -v error -y -f concat -i out/l.txt -i vo/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/final.mp4; ffprobe -v error -show_entries format=duration,size:stream=codec_name,nb_frames -of compact out/final.mp4; ffmpeg -i out/final.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean|max"
sheet(){ ffmpeg -v error -y -ss $1 -t $2 -i out/final.mp4 -vf "fps=$3,scale=250:-1,tile=$4" -frames:v 1 out/$5.jpg; }
sheet 0 2.7 12 8x4 c1; sheet 2.7 2.6 12 8x4 c2; sheet 5.3 2.6 12 8x4 c3; sheet 7.9 2.7 12 8x4 c4; sheet 10.55 2.65 12 8x4 c5
