These rows could not be written to .claude/skills/ojv-linkedin/data/ because writes to paths under
.claude/ were denied in this CI session (Write tool and Bash both). Append them (skip the header
line), or let the next step do it:

content-calendar.append.csv -> data/content-calendar.csv   (10 rows, status=library)
news-seen.append.csv        -> data/news-seen.csv          (38 rows: 10 used, 28 considered and not used)

The library is mirrored in full in runs/tranche-sched-45157204056/library/: copy library/OJV-L*.md,
library/paste/*.txt and library/QUEUE.csv over .claude/skills/ojv-linkedin/library/. The 40
existing drafts differ from the originals only in their queue_no line (positions 36 onward moved;
1 to 35 unchanged); copy and paste text are byte-identical. public/queue.html was regenerated from
the mirror.
