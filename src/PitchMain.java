import java.util.Arrays;
import mars.MarsLaunch;
import mars.mips.instructions.CustomAssembly;
import mars.mips.instructions.LanguageLoader;
import mars.mips.instructions.customlangs.PitchASM;

public final class PitchMain {
    public static void main(String[] args) {
        for (CustomAssembly language : LanguageLoader.assemblyList) {
            language.enabled = false;
        }
        PitchASM pitch = new PitchASM();
        pitch.enabled = true;
        LanguageLoader.assemblyList.add(pitch);

        // MARS handles assembly, execution, diagnostics and machine-code dumps.
        if (args.length == 0) {
            System.out.println("Usage: java -jar PitchASM.jar program.asm");
            return;
        }
        String[] options = {"nc", "me", "ae2", "se3"};
        String[] command = Arrays.copyOf(options, options.length + args.length);
        System.arraycopy(args, 0, command, options.length, args.length);
        new MarsLaunch(command);
    }
}
