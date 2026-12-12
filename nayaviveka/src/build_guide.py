# builds out/nayaviveka_guide.html from guide.css + guide_body.html
import os
D=os.path.dirname(os.path.abspath(__file__))
head='''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>図解 ナヤヴィヴェーカ</title>
<meta name="description" content="バヴァナータ『ナヤヴィヴェーカ』（論理の章）の内容を、図と表で解説する。">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@600;800&family=Zen+Kaku+Gothic+New:wght@400;500;700&family=Gentium+Book+Plus:ital,wght@0,400;0,700;1,400&display=swap">
'''
css=open(D+'/guide.css').read(); body=open(D+'/guide_body.html').read()
open(D+'/../out/nayaviveka_guide.html','w').write(head+css+'\n</head>\n'+body)
