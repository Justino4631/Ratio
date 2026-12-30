# Ratio

Ratio uses AI to analyze articles, extracting real facts and evidence and breaking down often complicated debates so the user
or consumer can decide for themselves their opinion on the issue. As so often news is biased and opinionated, many people are
feel alienated because the general public is so polarized in political views whenever they want to have an open debate about an issue. Ratio attempts to remedy this by providing users with true, real news while taking the opinions out of it, letting people
decide for themselves what they think based on the facts.

# Usage

You can go to https://justino4631.github.io/Ratio to try out my app. If something isn't working, email justin.m.baratta@gmail.com
detailing the issue and I'll do my best to rectify it ASAP.

# How It Works

The app uses python's FastAPI library in conjunction with a Render server as the backend, and the frontend webpage is hosted through GitHub pages and is standard HTML, CSS and JS. The frontend is pretty simple: type some text, click a couple buttons, and do some stuff, triggering methods which fetch to the backend Render server.

The backend is where the cool functionality lies. It's all programmed in python. I used tavily to find news articles based on a certain topic, and originally I was gonna use a vectorized embedding model with google's python news package to find articles but that rate limited me a lot and honestly tavily is a lot easier to use. I do only have 1000 tavily search credits but in testing I was smart and only used 8 so it should last for quite a while.

As for analyzing the articles, I use Google's genai package to make calls to Gemini and just put the article text as well as other information about the author, publisher, publish date, etc... and tell it to summarize the article, evaluate bias, as well as extract meaningful facts. There is another part too, which I call the 'debate breakdown'. This is where, using all the article analyses, Google Gemini will construct an argument for every side which has a part in the issue/problem debated. This argument breakdown consists of a main summary, evidence, as well as logical flaws and biases which weaken the argument. The articles also have a bias score from 1-10 (1 being low, 10 being high) and the arguments have a strength index (1 being low, 10 being high), and while these scores are allocated somewhat arbitrarily by the AI, they are only based on the articles and the actual evidence each side uses and provides a somewhat accurate depiction of each side's arguments. *It is still up to the user to decide their opinion on the matter*

# AI Usage

As you can see, some of the code isn't mine. However, for 90% of the project, the code was all mine, including implementation of tavily search, extracting data from articles returned by tavily, connecting to gemini, creating the basic frontend, constructing the get and post methods, creating article analyses, and breaking down debates.

Nevertheless, doing the UI myself would take far too long so I had Claude create the UI (which should be mostly kept to the index.css file and a litte bit in index.html). To make some optimizations (using Postgres database on Render to store every article analysis and debate breakdown done so I don't burn through credits, not that I will...) I also used Claude. This is why the main.js file looks AI generated, because some of it is, but ALL the initial and core functionality was implemented completely by me. That holds for the whole project. AI was only utilized for pretty UI and making optimizations that I didn't have time to make.