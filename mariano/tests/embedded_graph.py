from corio import Path
from gremlin_python.driver.remote_connection import RemoteConnection, RemoteTraversal
from gremlin_python.process.traversal import Traverser
from gremlin_python.structure.io.graphsonV3d0 import GraphSONReader, GraphSONWriter
import jpype


class EmbeddedConnection(RemoteConnection):
    def __init__(self, lib_dir):
        super().__init__('embedded', 'g')
        jpype.startJVM(classpath=[str(Path(lib_dir) / '*')], convertStrings=True)
        factory = jpype.JClass('org.janusgraph.core.JanusGraphFactory')
        self.graph = factory.build().set('storage.backend', 'inmemory').open()
        self.source = self.graph.traversal()
        translator = jpype.JClass('org.apache.tinkerpop.gremlin.jsr223.JavaTranslator')
        self.translator = translator.of(self.source)
        mapper = jpype.JClass('org.apache.tinkerpop.gremlin.structure.io.graphson.GraphSONMapper')
        self.mapper = mapper.build().create().createMapper()
        self.bytecode_type = jpype.JClass('org.apache.tinkerpop.gremlin.process.traversal.Bytecode')
        self.writer = GraphSONWriter()
        self.reader = GraphSONReader()

    def submit(self, bytecode):
        encoded = self.writer.write_object(bytecode)
        decoded = self.mapper.readValue(encoded, self.bytecode_type.class_)
        results = self.translator.translate(decoded).toList()
        values = self.reader.read_object(self.mapper.writeValueAsString(results))
        self.graph.tx().commit()
        return RemoteTraversal(Traverser(value) for value in values)

    def close(self):
        self.source.close()
        self.graph.close()
