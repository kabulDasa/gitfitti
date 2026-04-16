#!/usr/bin/env python3
"""
gitfiti

noun : Carefully crafted graffiti in a github commit history calendar

Python 3 port — fixes urllib2 → urllib.request, raw_input → input,
replaces the dead contributions_calendar_data endpoint, and uses HTTPS
with 'main' as the default branch.
"""

import datetime
import math
import itertools
import urllib.request
import json

TITLE = '''
          _ __  _____ __  _
   ____ _(_) /_/ __(_) /_(_)
  / __ `/ / __/ /_/ / __/ /
 / /_/ / / /_/ __/ / /_/ /
 \__, /_/\__/_/ /_/\__/_/
/____/
'''

KITTY = [
[0,0,0,4,0,0,0,0,4,0,0,0],
[0,0,4,2,4,4,4,4,2,4,0,0],
[0,0,4,2,2,2,2,2,2,4,0,0],
[2,2,4,2,4,2,2,4,2,4,2,2],
[0,0,4,2,2,3,3,2,2,4,0,0],
[2,2,4,2,2,2,2,2,2,4,2,2],
[0,0,0,3,4,4,4,4,3,0,0,0]]

ONEUP = [
[0,4,4,4,4,4,4,4,0],
[4,3,2,2,1,2,2,3,4],
[4,2,2,1,1,1,2,2,4],
[4,3,4,4,4,4,4,3,4],
[4,4,1,4,1,4,1,4,4],
[0,4,1,1,1,1,1,4,0],
[0,0,4,4,4,4,4,0,0]]

ONEUP2 = [
[0,0,4,4,4,4,4,4,4,0,0],
[0,4,2,2,1,1,1,2,2,4,0],
[4,3,2,2,1,1,1,2,2,3,4],
[4,3,3,4,4,4,4,4,3,3,4],
[0,4,4,1,4,1,4,1,4,4,0],
[0,0,4,1,1,1,1,1,4,0,0],
[0,0,0,4,4,4,4,4,0,0,0]]

HACKERSCHOOL = [
[4,4,4,4,4,4],
[4,3,3,3,3,4],
[4,1,3,3,1,4],
[4,3,3,3,3,4],
[4,4,4,4,4,4],
[0,0,4,4,0,0],
[4,4,4,4,4,4]]

OCTOCAT = [
[0,0,0,4,0,0,0,4,0],
[0,0,4,4,4,4,4,4,4],
[0,0,4,1,3,3,3,1,4],
[4,0,3,4,3,3,3,4,3],
[0,4,0,0,4,4,4,0,0],
[0,0,4,4,4,4,4,4,4],
[0,0,4,0,4,0,4,0,4]]

OCTOCAT2 = [
[0,0,4,0,0,4,0],
[0,4,4,4,4,4,4],
[0,4,1,3,3,1,4],
[0,4,4,4,4,4,4],
[4,0,0,4,4,0,0],
[0,4,4,4,4,4,0],
[0,0,0,4,4,4,0]]

HELLO = [
[0,1,0,0,0,0,0,0,0,1,0,1,0,0,0,0,0,4],
[0,2,0,0,0,0,0,0,0,2,0,2,0,0,0,0,0,4],
[0,3,3,3,0,2,3,3,0,3,0,3,0,1,3,1,0,3],
[0,4,0,4,0,4,0,4,0,4,0,4,0,4,0,4,0,3],
[0,3,0,3,0,3,3,3,0,3,0,3,0,3,0,3,0,2],
[0,2,0,2,0,2,0,0,0,2,0,2,0,2,0,2,0,0],
[0,1,0,1,0,1,1,1,0,1,0,1,0,1,1,1,0,4]]

HIREME = [
[1,0,0,0,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
[2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
[3,3,3,0,2,0,3,3,3,0,2,3,3,0,0,3,3,0,3,0,0,2,3,3],
[4,0,4,0,4,0,4,0,0,0,4,0,4,0,0,4,0,4,0,4,0,4,0,4],
[3,0,3,0,3,0,3,0,0,0,3,3,3,0,0,3,0,3,0,3,0,3,3,3],
[2,0,2,0,2,0,2,0,0,0,2,0,0,0,0,2,0,2,0,2,0,2,0,0],
[1,0,1,0,1,0,1,0,0,0,1,1,1,0,0,1,0,1,0,1,0,1,1,1]]

ASCII_TO_NUMBER = {
  '_': 0,
  '_': 1,
  '~': 2,
  '=': 3,
  '*': 4
}

def str_to_sprite(content):
    lines = content.split('\n')
    lines = list(filter(lambda line: len(line) != 0, lines))
    split_lines = list(map(list, lines))
    for line in split_lines:
        for index, char in enumerate(line):
            line[index] = ASCII_TO_NUMBER.get(char, 0)
    return split_lines

ONEUP_STR = str_to_sprite("""
 *******
*=~~-~~=*
*~~---~~*
*=*****=*
**-*-*-**
 *-----*
  *****
""")

IMAGES = {
'kitty': KITTY,
'oneup':ONEUP,
'oneup2':ONEUP2,
'hackerschool':HACKERSCHOOL,
'octocat':OCTOCAT,
'octocat2':OCTOCAT2,
'hello':HELLO,
'hireme':HIREME,
'oneup_str':ONEUP_STR
}

def load_images(img_names):
    """loads user images from given file(s)"""
    if img_names[0] == '':
        return dict()
    for image_name in img_names:
        img = open(image_name)
        loaded_imgs = {}
        img_list = ''
        name = img.readline().replace('\n', '')
        name = name[1:]

        while True:
            img_line = img.readline()
            if img_line == '':
                break
            img_line.replace('\n', '')
            if(img_line[0] == ':'):
                loaded_imgs[name] = json.loads(img_list)
                name = img_line[1:]
                img_list = ''
            else:
                img_list += img_line
        loaded_imgs[name] = json.loads(img_list)
        return loaded_imgs

def get_calendar(username, base_url='https://github.com/'):
    """retrieves the max daily commit count by scraping the contributions page"""
    import re
    url = base_url + 'users/' + username + '/contributions'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'gitfiti'})
        html = urllib.request.urlopen(req).read().decode('utf-8')
        counts = [int(c) for c in re.findall(r'data-count="(\d+)"', html)]
        return max(counts) if counts else 1
    except Exception as e:
        print("Could not fetch contribution calendar: {0}".format(e))
        return 1

def max_commits(input):
    """accepts an int (from get_calendar) or legacy list of (date,count) pairs"""
    if isinstance(input, int):
        return input
    output = sorted(set(input[i][1] for i in range(len(input))), reverse=True)
    return output[0]

def multiplier(max_commits):
    """calculates a multiplier to scale github colors to commit history"""
    m = max_commits / 4.0
    if m == 0: return 1
    return int(math.ceil(m))

def get_start_date():
    """returns a datetime object for the first sunday after one year ago today
    at 12:00 noon"""
    d = datetime.datetime.today()
    date = datetime.datetime(d.year-1, d.month, d.day, 12)
    weekday = datetime.datetime.weekday(date)
    while weekday < 6:
        date = date + datetime.timedelta(1)
        weekday = datetime.datetime.weekday(date)
    return date

def date_gen(start_date, offset=0):
    """generator that returns the next date. The offset is in weeks."""
    start = offset * 7
    for i in itertools.count(start):
        yield start_date + datetime.timedelta(i)

def values_in_date_order(image, multiplier=1):
    height = 7
    width = len(image[0])
    for w in range(width):
        for h in range(height):
            yield image[h][w] * multiplier

def commit(content, commitdate):
    template = ("""echo {0} >> gitfiti\n"""
    """GIT_AUTHOR_DATE={1} GIT_COMMITTER_DATE={2} """
    """git commit -a -m "gitfiti" > /dev/null\n""")
    return template.format(content, commitdate.isoformat(),
            commitdate.isoformat())

def fake_it(image, start_date, username, repo, offset=0, multiplier=1,
        git_url='https://github.com'):
    template = ('#!/bin/bash\n'
        'REPO={0}\n'
        'git init $REPO\n'
        'cd $REPO\n'
        'git checkout -b main\n'
        'touch README.md\n'
        'git add README.md\n'
        'touch gitfiti\n'
        'git add gitfiti\n'
        '{1}\n'
        'git remote add origin {2}/{3}/$REPO.git\n'
        'git pull origin main --allow-unrelated-histories 2>/dev/null || true\n'
        'git push -u origin main\n')
    strings = []
    for value, date in zip(values_in_date_order(image, multiplier),
            date_gen(start_date, offset)):
        for i in range(value):
            strings.append(commit(i, date))
    return template.format(repo, "".join(strings), git_url, username)

def save(output, filename):
    with open(filename, "w") as f:
        f.write(output)

def main():
    print(TITLE)
    print("Enter github url")
    ghe = input("Enter nothing for https://github.com/ to be used: ")
    print('Enter your github username:')
    username = input(">")
    if not ghe:
        git_base = "https://github.com/"
        max_c = get_calendar(username)
    else:
        max_c = get_calendar(username, base_url=ghe)
        git_base = ghe
    m = multiplier(max_c)

    print('Enter name of the repo to be used by gitfiti:')
    repo = input(">")

    print('Enter number of weeks to offset the image (from the left):')
    offset = input(">")
    offset = int(offset) if offset else 0

    print(('By default gitfiti.py matches the darkest pixel to the highest\n'
           'number of commits found in your github commit/activity calendar,\n'
           '\n'
           'Currently this is : {0} commits\n'
           '\n'
           'Enter the word "gitfiti" to exceed your max\n'
           '(this option generates WAY more commits)\n'
           'Any other input will cause the default matching behavior'
           ).format(max_c))
    match_input = input(">")
    match = m if match_input == "gitfiti" else 1

    print('enter file(s) to load images from (blank if not applicable)')
    img_names = input(">").split(' ')
    images = dict(IMAGES, **load_images(img_names))

    print('enter the image name to gitfiti')
    print('images: ' + ", ".join(images.keys()))
    image_name = input(">")
    try:
        image = images[image_name]
    except (KeyError, TypeError):
        image = IMAGES['kitty']

    if not ghe:
        output = fake_it(image, get_start_date(), username, repo, offset,
                m * match)
    else:
        git_url = input("Enter git url like https://github.yourdomain.com: ")
        output = fake_it(image, get_start_date(), username, repo, offset,
                m * match, git_url=git_url)

    save(output, 'gitfiti.sh')
    print('gitfiti.sh saved.')
    print('Create a new(!) repo at: {0}new and run it.'.format(git_base))

if __name__ == '__main__':
    main()
