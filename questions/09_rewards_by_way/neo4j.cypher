MATCH (:Boss {name: $boss})-[g:GIVES]->(r)
WITH g.how AS how, r.name AS reward ORDER BY how, reward
RETURN how, collect(reward) AS rewards
ORDER BY how
