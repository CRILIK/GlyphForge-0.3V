import javax.tools.ToolProvider;
import java.nio.file.Files;
import java.nio.file.Path;
public class CompileCore {
 public static void main(String[] args) throws Exception {
  Files.createDirectories(Path.of(args[0]));
  String base="app/src/main/java/com/example/glyphforge/";
  int rc=ToolProvider.getSystemJavaCompiler().run(null,null,null,"-d",args[0],base+"GlyphMatrixGeometry.java",base+"CharacterCatalog.java",base+"MusicCharacters.java",base+"MusicRhythm.java","tests/CatDump.java","tests/RhythmTest.java");
  if(rc!=0)System.exit(rc);
 }
}
