"""Loads the facts into MongoDB and Neo4j and asks both the same questions.

Addresses come from MONGO_URI and NEO4J_URI. Loading replaces the MongoDB database `soulsdb`
and deletes every node in the Neo4j database, so use the containers from docker-compose.yml.
"""

from __future__ import annotations

import os
import re
from typing import Any

from pymongo import MongoClient

from neo4j import GraphDatabase
from soulsdb import jsliteral
from soulsdb.build import ROOT
from soulsdb.dataset import Dataset
from soulsdb.questions import Question
from soulsdb.reference import Rows

MONGO_URI = os.environ.get("MONGO_URI", f"mongodb://localhost:{os.environ.get('MONGO_PORT', '27017')}")
NEO4J_URI = os.environ.get("NEO4J_URI", f"bolt://localhost:{os.environ.get('NEO4J_BOLT_PORT', '7687')}")
_SCHEMA_CALL = re.compile(r"^db\.(?:(\w+)\.)?(createCollection|createIndex|createView)\(", re.M)


def without_empty(value: Any) -> Any:
    """Neo4j returns null for a missing property, MongoDB leaves the field out. Both mean the same here."""
    if isinstance(value, dict):
        return {key: without_empty(item) for key, item in value.items() if item is not None}
    if isinstance(value, list):
        return [without_empty(item) for item in value]
    return value


class Mongo:
    def __init__(self, uri: str = MONGO_URI):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        self.db = self.client["soulsdb"]

    @property
    def version(self) -> str:
        return self.client.server_info()["version"]

    def load(self, data: Dataset) -> dict[str, int]:
        self.client.drop_database(self.db.name)
        code = (ROOT / "mongo" / "schema.js").read_text(encoding="utf-8")
        for call in _SCHEMA_CALL.finditer(code):
            self._define(call[1], call[2], jsliteral.arguments(code, call.end()))
        for name in ("places", "items", "bosses"):
            self.db[name].insert_many(getattr(data, name))
        return {name: self.db[name].count_documents({}) for name in ("places", "items", "bosses", "links")}

    def _define(self, collection: str, method: str, arguments: list) -> None:
        if method == "createCollection":
            self.db.create_collection(arguments[0], **(arguments[1] if len(arguments) > 1 else {}))
        elif method == "createView":
            name, source, pipeline = arguments
            self.db.create_collection(name, viewOn=source, pipeline=pipeline)
        else:
            self.db[collection].create_index(list(arguments[0].items()), **(arguments[1] if len(arguments) > 1 else {}))

    def ask(self, question: Question, params: dict | None = None) -> Rows:
        query = question.mongo_query(question.params if params is None else params)
        return without_empty(list(getattr(self.db[query.collection], query.method)(*query.arguments)))

    def close(self) -> None:
        self.client.close()


class Neo4j:
    def __init__(self, uri: str = NEO4J_URI):
        self.driver = GraphDatabase.driver(uri, connection_timeout=5)
        self.driver.verify_connectivity()  # without this a query is retried for 30 seconds

    @property
    def version(self) -> str:
        return self.driver.get_server_info().agent.removeprefix("Neo4j/")

    def load(self, data: Dataset) -> dict[str, int]:
        self.run("MATCH (n) DETACH DELETE n")
        for file in ("schema.cypher", "load.cypher"):
            for statement in statements((ROOT / "neo4j" / file).read_text(encoding="utf-8")):
                self.run(statement, places=data.places, items=data.items, bosses=data.bosses)
        nodes = self.run("MATCH (n) RETURN labels(n)[0] AS label, count(*) AS n ORDER BY label")
        links = self.run("MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS n ORDER BY type")
        return {row["label"]: row["n"] for row in nodes} | {row["type"]: row["n"] for row in links}

    def run(self, cypher: str, **params) -> Rows:
        return [record.data() for record in self.driver.execute_query(cypher, params, database_="neo4j").records]

    def ask(self, question: Question, params: dict | None = None) -> Rows:
        return without_empty(self.run(question.cypher, **(question.params if params is None else params)))

    def close(self) -> None:
        self.driver.close()


def statements(code: str) -> list[str]:
    """Cypher statements of a file, separated by a semicolon at the end of a line."""
    return [part.strip() for part in re.split(r";[ \t]*(?:\n|$)", code) if part.strip()]
