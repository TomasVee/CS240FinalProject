package mars.mips.instructions.customlangs;

import mars.Globals;
import mars.ProcessingException;
import mars.ProgramStatement;
import mars.mips.hardware.AddressErrorException;
import mars.mips.hardware.Memory;
import mars.mips.hardware.RegisterFile;
import mars.mips.instructions.BasicInstruction;
import mars.mips.instructions.BasicInstructionFormat;
import mars.mips.instructions.CustomAssembly;
import mars.mips.instructions.SimulationCode;
import mars.simulator.Exceptions;
import mars.util.SystemIO;

public class PitchASM extends CustomAssembly {
    public String getName() { return "PitchASM"; }
    public String getDescription() { return "Operate a soccer match scoreboard."; }

    private static final String REG = " fffff 000000000000000000000";
    private static final String PAIR = " fffff sssss 0000000000000000";
    private static final String SLOT = " fffff sssss 0000000000000000";

    private void define(String syntax, String meaning, BasicInstructionFormat type,
                        String mask, SimulationCode action) {
        instructionList.add(new BasicInstruction(syntax, meaning, type, mask, action));
    }

    private static int value(ProgramStatement st, int position) {
        return RegisterFile.getValue(st.getOperands()[position]);
    }

    private static void write(ProgramStatement st, int value) {
        RegisterFile.updateRegister(st.getOperands()[0], value);
    }

    private static int slotAddress(ProgramStatement st) {
        return Memory.dataSegmentBaseAddress + 4 * st.getOperands()[1];
    }

    private static void readKick(ProgramStatement st) throws ProcessingException {
        int result;
        try {
            result = SystemIO.readInteger(5);
        } catch (NumberFormatException | NullPointerException badInput) {
            throw invalidKick(st);
        }
        if (result != 0 && result != 1) {
            throw invalidKick(st);
        }
        write(st, result);
    }

    private static ProcessingException invalidKick(ProgramStatement st) {
        return new ProcessingException(st, "Invalid kick. Enter 0 or 1.",
                                       Exceptions.SYSCALL_EXCEPTION);
    }

    @Override
    protected void populate() {
        BasicInstructionFormat r = BasicInstructionFormat.R_FORMAT;
        BasicInstructionFormat i = BasicInstructionFormat.I_FORMAT;
        define("set $t0,-100", "Set register to signed constant", i,
               "000001 fffff 00000 ssssssssssssssss", st -> write(st, (short) st.getOperands()[1]));
        define("pass $t0,$t1", "Copy second register into first", r, "000010" + PAIR,
               st -> write(st, value(st, 1)));
        define("add $t0,$t1", "Add second register to first", r, "000011" + PAIR,
               st -> write(st, value(st, 0) + value(st, 1)));
        define("sub $t0,$t1", "Subtract second register from first", r, "000100" + PAIR,
               st -> write(st, value(st, 0) - value(st, 1)));
        define("and $t0,$t1", "Bitwise AND into first register", r, "000101" + PAIR,
               st -> write(st, value(st, 0) & value(st, 1)));
        define("goal $t0", "Add one goal", r, "000110" + REG,
               st -> write(st, value(st, 0) + 1));
        define("jump target", "Jump to label", BasicInstructionFormat.J_FORMAT,
               "000111 ffffffffffffffffffffffffff", st -> {
                   int target = (RegisterFile.getProgramCounter() & 0xF0000000)
                                | (st.getOperands()[0] << 2);
                   Globals.instructionSet.processJump(target);
               });
        define("jz $t0,target", "Branch when register is zero", BasicInstructionFormat.I_BRANCH_FORMAT,
               "001000 fffff 00000 ssssssssssssssss", st -> {
                   if (value(st, 0) == 0) {
                       Globals.instructionSet.processBranch((short) st.getOperands()[1]);
                   }
               });
        define("save $t0,5", "Write register to scoreboard slot", i, "001001" + SLOT, st -> {
            try {
                Globals.memory.setWord(slotAddress(st), value(st, 0));
            } catch (AddressErrorException error) {
                throw new ProcessingException(st, error);
            }
        });
        define("load $t0,5", "Read scoreboard slot into register", i, "001010" + SLOT, st -> {
            try {
                write(st, Globals.memory.getWord(slotAddress(st)));
            } catch (AddressErrorException error) {
                throw new ProcessingException(st, error);
            }
        });
        define("kick $t0", "Read one kick result", r, "001011" + REG, PitchASM::readKick);
        define("show $t0", "Print signed integer and newline", r, "001100" + REG,
               st -> SystemIO.printString(value(st, 0) + "\n"));
        define("whistle", "End match", r, "001101 00000000000000000000000000",
               st -> { throw new ProcessingException(); });
    }
}
