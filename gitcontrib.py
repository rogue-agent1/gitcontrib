#!/usr/bin/env python3
"""gitcontrib - Git contribution heatmap and stats."""
import subprocess, argparse, collections, time, sys

def git(*args, cwd='.'):
    r = subprocess.run(['git'] + list(args), capture_output=True, text=True, cwd=cwd)
    return r.stdout.strip()

def main():
    p = argparse.ArgumentParser(description='Git contribution stats')
    p.add_argument('path', nargs='?', default='.')
    p.add_argument('-a', '--author', help='Filter by author')
    p.add_argument('--since', default='1 year ago')
    p.add_argument('--heatmap', action='store_true', help='Show commit heatmap')
    p.add_argument('--hours', action='store_true', help='Commits by hour')
    p.add_argument('--streak', action='store_true', help='Show commit streaks')
    args = p.parse_args()

    log_args = ['log', '--format=%aI', f'--since={args.since}']
    if args.author: log_args.append(f'--author={args.author}')
    dates_raw = git(*log_args, cwd=args.path).split('\n')
    dates_raw = [d for d in dates_raw if d]

    if not dates_raw:
        print("No commits found."); return

    # Parse dates
    days = collections.Counter()
    hours = collections.Counter()
    weekdays = collections.Counter()
    for d in dates_raw:
        date_part = d[:10]
        hour = int(d[11:13])
        days[date_part] += 1
        hours[hour] += 1
        # Get weekday from date string
        import datetime
        dt = datetime.date.fromisoformat(date_part)
        weekdays[dt.weekday()] += 1

    if args.hours:
        print("Commits by hour:")
        max_h = max(hours.values()) if hours else 1
        for h in range(24):
            count = hours.get(h, 0)
            bar = '█' * int(count / max_h * 30) if max_h else ''
            print(f"  {h:02d}:00  {count:>4}  {bar}")
        return

    if args.heatmap:
        print("Weekly commit heatmap (last 52 weeks):\n")
        day_names = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
        import datetime
        today = datetime.date.today()
        start = today - datetime.timedelta(days=364)
        
        blocks = [' ', '░', '▒', '▓', '█']
        max_day = max(days.values()) if days else 1
        
        for dow in range(7):
            sys.stdout.write(f"  {day_names[dow]} ")
            d = start + datetime.timedelta(days=(dow - start.weekday()) % 7)
            while d <= today:
                count = days.get(d.isoformat(), 0)
                level = min(int(count / max_day * 4), 4) if count else 0
                sys.stdout.write(blocks[level])
                d += datetime.timedelta(days=7)
            print()
        print(f"\n  {len(dates_raw)} commits, {len(days)} active days")
        return

    if args.streak:
        import datetime
        sorted_days = sorted(days.keys())
        if not sorted_days: return
        
        max_streak = current = 1
        for i in range(1, len(sorted_days)):
            d1 = datetime.date.fromisoformat(sorted_days[i-1])
            d2 = datetime.date.fromisoformat(sorted_days[i])
            if (d2 - d1).days == 1:
                current += 1
                max_streak = max(max_streak, current)
            else:
                current = 1
        
        # Current streak
        today = datetime.date.today()
        curr_streak = 0
        d = today
        while d.isoformat() in days:
            curr_streak += 1
            d -= datetime.timedelta(days=1)
        
        print(f"  Longest streak: {max_streak} days")
        print(f"  Current streak: {curr_streak} days")
        print(f"  Active days:    {len(days)}")
        print(f"  Total commits:  {len(dates_raw)}")
        print(f"  Avg/active day: {len(dates_raw)/len(days):.1f}")
        return

    # Default: summary
    day_names = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
    print(f"  Commits:     {len(dates_raw)}")
    print(f"  Active days: {len(days)}")
    print(f"  Period:      {args.since}")
    print(f"\n  By weekday:")
    for i in range(7):
        count = weekdays.get(i, 0)
        print(f"    {day_names[i]}: {count}")

if __name__ == '__main__':
    main()
