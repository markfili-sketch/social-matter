# A guide for beginners (SM13)

## 1. The rule

Four friends: A and B both know C, and C knows D. A and B start a rumor.

```
A ──┐
    C ── D
B ──┘
```

Suppose people repeat a rumor only after hearing it from **two** different friends.

- **Step 1.** C hears it from A and from B, so C repeats it.
- **Step 2.** D hears it only from C. One source is not enough. D knows the rumor
  and stays silent.

Three people out of four repeat it: 75%. If **one** friend were enough, D would
repeat it too, and the share would be 100%.

Everyone decides at the same moment, looking at the previous step. Otherwise D
could react to C before C has even spoken.

## 2. Two schools

Take two schools of 200 students, each with exactly eight friends. In the first,
90% of friendships stay inside the class. In the second, half cross classes. The
same five students start the rumor in both.

The five starters are in one class. When most friendships stay inside it, two
starters often share a friend, so someone soon hears the rumor twice. Friendships
across classes scatter the starters' contacts, but they are the only way out.

So both extremes fail. With very few cross-class friendships the rumor fills its class
and stays there. With very many it may never get going. In our experiments it traveled
best in between, and the best mix depended on how strict the rule was.

Try it yourself: open `simulator/index.html` in a browser.

## 3. Sharing is not believing

"The library will close in May is **false**" repeats the sentence in order to deny
it. A counter that only sees the sentence records a share. So the charts here say
how far a message travels under a rule. They say nothing about what anyone
believes.

## Check your understanding

1. Why can D receive the rumor without repeating it?
2. What changes between the two schools, and what stays the same?
3. Why does a chart of shares not reveal beliefs?

<details><summary>Answers</summary>

1. D has one source and the rule asks for two.
2. The share of friendships that cross classes changes, and with it triangles and
   distances. The number of students, the friends per student and the starters stay
   the same.
3. People can share a message to quote it, question it or deny it.

</details>

This check has not yet been tried with a reader outside the project.
