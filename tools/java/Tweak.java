import java.lang.classfile.*;
import java.lang.classfile.attribute.*;
import java.lang.constant.ClassDesc;
import java.lang.reflect.AccessFlag;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;

/**
 * Compile-time stand-in for Loom: applies access wideners / class tweakers to the game jar so plain javac sees what exists at runtime.
 * usage: java Tweak.java game.jar out.jar tweaker...      (tweaker = file, or jar!entry)
 * From dependency jars only transitive-* lines are applied; from plain files (our own modules) every line is.
 */
public class Tweak {
    static final Map<String, Set<String>> CLS = new HashMap<>(), FIELD = new HashMap<>(), METHOD = new HashMap<>(), IFACE = new HashMap<>();
    static final int PUBLIC = ClassFile.ACC_PUBLIC, PRIVATE = ClassFile.ACC_PRIVATE, PROTECTED = ClassFile.ACC_PROTECTED, FINAL = ClassFile.ACC_FINAL;

    public static void main(String[] a) throws Exception {
        for (int i = 2; i < a.length; i++) {
            int bang = a[i].indexOf("!");
            if (bang < 0) { read(Files.readString(Path.of(a[i])), true, a[i]); continue; }
            try (var z = new ZipFile(a[i].substring(0, bang))) {
                read(new String(z.getInputStream(z.getEntry(a[i].substring(bang + 1))).readAllBytes(), "UTF-8"), false, a[i]);
            }
        }
        Set<String> targets = new HashSet<>(CLS.keySet());
        for (var m : List.of(FIELD, METHOD)) m.keySet().forEach(k -> targets.add(k.substring(0, k.indexOf(' '))));
        targets.addAll(IFACE.keySet());
        Set<String> missing = new TreeSet<>(targets);
        int n = 0;
        Path tmp = Path.of(a[1] + ".tmp" + ProcessHandle.current().pid());
        try (var in = new ZipFile(a[0]); var out = new ZipOutputStream(Files.newOutputStream(tmp))) {
            out.setLevel(1);
            for (var it = in.entries(); it.hasMoreElements(); ) {
                ZipEntry e = it.nextElement();
                if (!e.getName().endsWith(".class")) continue;
                byte[] b = in.getInputStream(e).readAllBytes();
                String name = e.getName().substring(0, e.getName().length() - 6);
                missing.remove(name);
                byte[] c = apply(name, b);
                if (c != b) n++;
                out.putNextEntry(new ZipEntry(e.getName())); out.write(c); out.closeEntry();
            }
        }
        Files.move(tmp, Path.of(a[1]), StandardCopyOption.REPLACE_EXISTING);
        System.out.println("tweaked " + n + " classes" + (missing.isEmpty() ? "" : ", targets not in game jar: " + missing.size()));
    }

    static void read(String text, boolean own, String where) {
        boolean header = true;
        for (String line : text.split("\\R")) {
            int h = line.indexOf('#'); if (h >= 0) line = line.substring(0, h);
            line = line.strip(); if (line.isEmpty()) continue;
            if (header) { header = false; continue; }
            String[] p = line.split("\\s+");
            String op = p[0]; boolean tr = op.startsWith("transitive-"); if (tr) op = op.substring(11);
            if (!tr && !own) continue;
            if (op.equals("inject-interface")) { IFACE.computeIfAbsent(p[1], k -> new LinkedHashSet<>()).add(p[2]); continue; }
            switch (p[1]) {
                case "class" -> CLS.computeIfAbsent(p[2], k -> new HashSet<>()).add(op);
                case "field" -> { FIELD.computeIfAbsent(p[2] + " " + p[3] + " " + p[4], k -> new HashSet<>()).add(op); }
                case "method" -> { METHOD.computeIfAbsent(p[2] + " " + p[3] + " " + p[4], k -> new HashSet<>()).add(op); CLS.computeIfAbsent(p[2], k -> new HashSet<>()).add("member"); }
                default -> throw new IllegalArgumentException(where + ": " + line);
            }
        }
    }

    static int widen(int f, Set<String> ops) {
        if (ops == null) return f;
        if (ops.contains("accessible")) f = f & ~(PRIVATE | PROTECTED) | PUBLIC;
        if (ops.contains("extendable")) { if ((f & PUBLIC) == 0) f = f & ~PRIVATE | PROTECTED; f &= ~FINAL; }
        if (ops.contains("mutable")) f &= ~FINAL;
        return f;
    }
    static int widenClass(int f, Set<String> ops) {
        if (ops == null) return f;
        if (ops.contains("accessible") || ops.contains("extendable")) f = f & ~(PRIVATE | PROTECTED) | PUBLIC;
        if (ops.contains("extendable")) f &= ~FINAL;
        return f;
    }

    static byte[] apply(String name, byte[] b) {
        ClassModel m = ClassFile.of().parse(b);
        boolean inner = m.findAttribute(Attributes.innerClasses()).map(x -> x.classes().stream().anyMatch(i -> CLS.containsKey(i.innerClass().asInternalName()))).orElse(false);
        boolean self = CLS.containsKey(name) || IFACE.containsKey(name) || FIELD.keySet().stream().anyMatch(k -> k.startsWith(name + " "));
        if (!inner && !self) return b;
        Set<String> add = IFACE.getOrDefault(name, Set.of());
        return ClassFile.of().transformClass(m, ClassTransform.endHandler(cb -> {
            if (!add.isEmpty() && m.interfaces().isEmpty()) cb.withInterfaceSymbols(descs(add));
        }).andThen((cb, el) -> {
            switch (el) {
                case AccessFlags f -> cb.withFlags(widenClass(f.flagsMask(), CLS.get(name)));
                case Interfaces is when !add.isEmpty() -> {
                    List<ClassDesc> l = new ArrayList<>(is.interfaces().stream().map(x -> x.asSymbol()).toList());
                    for (ClassDesc d : descs(add)) if (!l.contains(d)) l.add(d);
                    cb.withInterfaceSymbols(l);
                }
                case SignatureAttribute s when !add.isEmpty() -> cb.with(SignatureAttribute.of(ClassSignature.parseFrom(s.signature().stringValue() + sig(m, add))));
                case InnerClassesAttribute ic -> cb.with(InnerClassesAttribute.of(ic.classes().stream().map(i ->
                    InnerClassInfo.of(i.innerClass(), i.outerClass(), i.innerName(), widenClass(i.flagsMask(), CLS.get(i.innerClass().asInternalName())))).toList()));
                case FieldModel f -> {
                    Set<String> ops = FIELD.get(name + " " + f.fieldName().stringValue() + " " + f.fieldType().stringValue());
                    if (ops == null) cb.with(f); else cb.transformField(f, (fb, fe) -> { if (fe instanceof AccessFlags x) fb.withFlags(widen(x.flagsMask(), ops)); else fb.with(fe); });
                }
                case MethodModel f -> {
                    Set<String> ops = METHOD.get(name + " " + f.methodName().stringValue() + " " + f.methodType().stringValue());
                    if (ops == null) cb.with(f); else cb.transformMethod(f, (fb, fe) -> { if (fe instanceof AccessFlags x) fb.withFlags(widen(x.flagsMask(), ops)); else fb.with(fe); });
                }
                default -> cb.with(el);
            }
        }));
    }
    static List<ClassDesc> descs(Set<String> s) { return s.stream().map(x -> ClassDesc.ofInternalName(x.replaceAll("<.*", ""))).distinct().toList(); }
    static String sig(ClassModel m, Set<String> add) { StringBuilder b = new StringBuilder(); add.forEach(x -> b.append('L').append(x).append(';')); return b.toString(); }
}
