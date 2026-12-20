package com.example.customer360;

import java.io.*;
import java.nio.file.Path;
import java.util.*;

public final class Chapter10Test {
    private static int passed;
    private static void check(boolean ok, String desc) {
        if (!ok) throw new AssertionError(desc);
        passed++;
        System.out.println("PASS ch10: " + desc);
    }
    @FunctionalInterface interface Action { void run() throws Exception; }
    private static void rejects(Class<? extends Throwable> type, Action action, String desc) throws Exception {
        try { action.run(); } catch (Exception ex) {
            if (!type.isInstance(ex)) throw ex;
            check(true, desc); return;
        }
        throw new AssertionError(desc);
    }
    private static List<String> ids(List<Customer> page) {
        return page.stream().map(Customer::getCustomerId).toList();
    }
    private static Customer row() { return new Customer("C1001","ABC Manufacturing","ACTIVE"); }
    static class TrackIn extends ByteArrayInputStream {
        boolean closed;
        TrackIn(byte[] bytes) { super(bytes); }
        public void close() { closed = true; }
    }
    static class TrackOut extends ByteArrayOutputStream {
        boolean closed;
        public void close() { closed = true; }
    }

    public static void main(String[] args) throws Exception {
        var service = new TrainingPageService();
        int[] released = {0};
        try (var traversal = new CursorTraversal(service, 2, 10, () -> released[0]++)) {
            check(traversal.getTotalResults().isEmpty(), "unknown total not fabricated");
            check(ids(traversal.getPage()).equals(List.of("C1001","C1002")), "first page");
            check(ids(traversal.getPage()).equals(List.of("C1003")), "terminal nonempty page");
            check(traversal.getPage().isEmpty() && traversal.requests()==2, "no fetch after terminal cursor");
        }
        check(released[0]==1, "owned resource released");
        try (var traversal=new CursorTraversal(service,1,10,()->{})) {
            check(ids(traversal.getPage()).equals(List.of("C1001")), "one-record page 1");
            check(ids(traversal.getPage()).equals(List.of("C1002")), "one-record page 2");
            check(ids(traversal.getPage()).equals(List.of("C1003")), "exact boundary");
            check(traversal.getPage().isEmpty(), "exact boundary terminal");
        }
        try (var traversal=new CursorTraversal((c,s)->new CustomerPage(List.of(),null),2,10,()->{})) {
            check(traversal.getPage().isEmpty() && traversal.requests()==1, "empty dataset");
            check(traversal.getPage().isEmpty() && traversal.requests()==1, "empty terminal not refetched");
        }
        try (var a=new CursorTraversal(service,2,10,()->{}); var b=new CursorTraversal(service,2,10,()->{})) {
            check(ids(a.getPage()).equals(ids(b.getPage())), "traversal state not shared");
            check(ids(a.getPage()).equals(ids(b.getPage())), "independent continuation");
        }
        rejects(IllegalArgumentException.class, ()->new CursorTraversal(service,0,10,()->{}), "invalid page size");
        rejects(IllegalArgumentException.class, ()->new CursorTraversal(service,201,10,()->{}), "oversize page size");
        rejects(IllegalArgumentException.class, ()->new CursorTraversal(service,1,0,()->{}), "invalid request budget");
        rejects(IllegalArgumentException.class, ()->service.fetch("expired",2), "invalid cursor rejected");
        try (var t=new CursorTraversal((c,s)->new CustomerPage(List.of(),"next"),2,10,()->{})) {
            rejects(IllegalStateException.class, t::getPage, "empty continuation rejected");
            rejects(IllegalStateException.class, t::getPage, "invalid response blocks further fetch");
        }
        try (var t=new CursorTraversal((c,s)->new CustomerPage(List.of(row()),"same"),2,10,()->{})) {
            t.getPage();
            rejects(IllegalStateException.class,t::getPage,"repeated cursor");
        }
        try (var t=new CursorTraversal((c,s)->new CustomerPage(List.of(row()),"a".equals(c)?"b":"a"),2,10,()->{})) {
            t.getPage();t.getPage();
            rejects(IllegalStateException.class,t::getPage,"longer cursor cycle");
        }
        try (var t=new CursorTraversal((c,s)->new CustomerPage(List.of(row(),row()),null),1,10,()->{})) {
            rejects(IllegalStateException.class,t::getPage,"too many records in page");
        }
        try (var t=new CursorTraversal((c,s)->new CustomerPage(List.of(new Customer()),null),2,10,()->{})) {
            rejects(IllegalStateException.class,t::getPage,"invalid record rejected");
        }
        int[] failures={0};
        List<String> cursors=new ArrayList<>();
        try (var t=new CursorTraversal((c,s)->{
            cursors.add(c);
            if(c!=null && failures[0]++==0) throw new IllegalStateException("synthetic transient");
            return service.fetch(c,s);
        },2,5,()->{})) {
            var result=new ArrayList<>(ids(t.getPage()));
            rejects(IllegalStateException.class,t::getPage,"page 2 injected failure");
            result.addAll(ids(t.getPage()));
            check(result.equals(List.of("C1001","C1002","C1003")),"same-cursor retry no missing or duplicate records");
            check(cursors.equals(Arrays.asList(null,"fixture-p3","fixture-p3")),"failed request did not advance cursor");
            check(t.requests()==3,"failed fetch consumes budget");
        }
        try (var t=new CursorTraversal((c,s)->{throw new IllegalStateException("fault");},2,2,()->{})) {
            rejects(IllegalStateException.class,t::getPage,"attempt 1 fault");
            rejects(IllegalStateException.class,t::getPage,"attempt 2 fault");
            rejects(IllegalStateException.class,t::getPage,"request cap blocks retry");
            check(t.requests()==2,"request cap counts attempts");
        }
        int[] closeCalls={0};
        var early=new CursorTraversal(service,1,10,()->closeCalls[0]++);
        early.getPage();early.close();early.close();
        check(closeCalls[0]==1,"early close idempotently releases owned resource");
        rejects(IllegalStateException.class,early::getPage,"no fetch after close");

        var in=new TrackIn(new byte[]{1,2,3});var out=new TrackOut();
        check(BoundedStreams.copy(in,out,3)==3 && Arrays.equals(out.toByteArray(),new byte[]{1,2,3}),"binary exact limit");
        check(!in.closed && !out.closed,"copy does not close caller-owned resources");
        in.close();out.close();
        check(in.closed && out.closed,"caller closes streams");
        var limited=new TrackOut();
        rejects(IOException.class,()->BoundedStreams.copy(new TrackIn(new byte[]{1,2,3}),limited,2),"over-limit stream rejected");
        check(limited.size()==2,"partial destination stays within byte budget");
        check(BoundedStreams.copy(new TrackIn(new byte[0]),new TrackOut(),0)==0,"empty binary stream");
        rejects(IOException.class,()->BoundedStreams.copy(new TrackIn(new byte[]{1}),new TrackOut(),0),"nonempty stream at zero limit");
        rejects(IllegalArgumentException.class,()->BoundedStreams.copy(new TrackIn(new byte[0]),new TrackOut(),-1),"negative byte limit");
        var generated=new InputStream() {
            long left=1024*1024;
            public int read() { if(left==0)return -1; left--;return 1; }
            public int read(byte[] b,int off,int len) {
                if(len>8192)throw new AssertionError("unbounded read");
                if(left==0)return -1;
                int n=(int)Math.min(left,len);Arrays.fill(b,off,off+n,(byte)1);left-=n;return n;
            }
        };
        check(BoundedStreams.copy(generated,OutputStream.nullOutputStream(),1024*1024)==1024*1024,
              "1 MiB synthetic transfer uses at most 8192-byte reads");
        try(InputStream csv=BoundedStreams.openTrainingExport(Path.of("chapters/10-pagination-streaming/training/customers.csv"))) {
            var sink=new ByteArrayOutputStream();
            BoundedStreams.copy(csv,sink,4096);
            check(sink.toString(java.nio.charset.StandardCharsets.UTF_8).contains("C1003,Gamma Services,ACTIVE"),"fixed training CSV readable");
        }
        System.out.println("Chapter 10 checks passed: "+passed);
    }
}
