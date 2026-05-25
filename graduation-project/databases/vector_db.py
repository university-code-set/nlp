from typing import Optional, Union

from chromadb import PersistentClient, CollectionMetadata, Collection
from chromadb.api import ClientAPI
from chromadb.errors import NotFoundError
from chromadb.api.types import (
    ID,
    OneOrMany,
    Metadata,
    URI,
    Image,
    Document,
    Embedding,
    PyEmbedding,
    Where,
    WhereDocument,
    Include,
    QueryResult
)


class VideoCollection:
    collection_name: str = None
    metadata: CollectionMetadata = {"hnsw:space": "ip"}

    def __init__(self, client: ClientAPI):
        self.client = client
        self.collection = self._get_collection()

    def _get_collection(self) -> Collection:
        collection: Collection
        try:
            collection = self.client.get_collection(self.collection_name)
        except NotFoundError:
            if self.collection_name is None:
                raise Exception("Collection name is not specified")
            collection = self.client.create_collection(self.collection_name, metadata=self.metadata)
        return collection

    def add(
        self, 
        ids: OneOrMany[ID],
        embeddings: Optional[
            Union[
                OneOrMany[Embedding],
                OneOrMany[PyEmbedding],
            ]
        ] = None,
        metadatas: Optional[OneOrMany[Metadata]] = None,
        documents: Optional[OneOrMany[Document]] = None,
        images: Optional[OneOrMany[Image]] = None,
        uris: Optional[OneOrMany[URI]] = None
    ):
        self.collection.add(
            ids,
            embeddings=embeddings,
            metadatas=metadatas,
            images=images,
            uris=uris,
            documents=documents
        )

    def query(
        self,
        query_embeddings: Optional[
            Union[
                OneOrMany[Embedding],
                OneOrMany[PyEmbedding],
            ]
        ] = None,
        query_texts: Optional[OneOrMany[Document]] = None,
        query_images: Optional[OneOrMany[Image]] = None,
        query_uris: Optional[OneOrMany[URI]] = None,
        ids: Optional[OneOrMany[ID]] = None,
        n_results: int = 10,
        where: Optional[Where] = None,
        where_document: Optional[WhereDocument] = None,
        include: Include = ["metadatas", "documents", "distances"]
    ) -> QueryResult:
        return self.collection.query(
            query_embeddings=query_embeddings,
            query_texts=query_texts,
            query_images=query_images,
            query_uris=query_uris,
            ids=ids,
            n_results=n_results,
            where=where,
            where_document=where_document,
            include=include
        )
    
    def count(self) -> int:
        return self.collection.count()


class SciceneCollection(VideoCollection):
    collection_name = "science"


class CourseCollection(VideoCollection):
    collection_name = "course"


class DocumentaryCollention(VideoCollection):
    collection_name = "documentary"


class VideoCollections:
    __client = PersistentClient("./databases/videodb")
    science_collection = SciceneCollection(__client)
    course_collection = CourseCollection(__client)
    documentary_collection = DocumentaryCollention(__client)
    
    def get_collection(self, video_type: str) -> VideoCollection:
        return VideoCollections.__getattribute__(self, f"{video_type}_collection")


video_collections = VideoCollections()
