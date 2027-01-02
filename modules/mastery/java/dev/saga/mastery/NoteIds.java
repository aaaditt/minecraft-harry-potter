package dev.saga.mastery;

import dev.saga.core.api.Subject;

import java.util.List;

/** Lets the client package read the generated note lists. */
public final class NoteIds {
    private NoteIds() {}
    public static List<String> notes(String subject) { return Tables.NOTES.get(Subject.byId(subject)); }
}
