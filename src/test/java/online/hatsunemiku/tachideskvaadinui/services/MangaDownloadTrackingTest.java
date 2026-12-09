package online.hatsunemiku.tachideskvaadinui.services;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

import com.vaadin.flow.signals.local.ValueSignal;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import online.hatsunemiku.tachideskvaadinui.services.client.DownloadClient;
import online.hatsunemiku.tachideskvaadinui.services.client.DownloadClient.DownloadChangeEvent;
import online.hatsunemiku.tachideskvaadinui.services.client.DownloadClient.EnqueuedChapter;
import org.junit.jupiter.api.Test;
import reactor.core.publisher.Sinks;

class MangaDownloadTrackingTest {
  private final Sinks.Many<List<DownloadChangeEvent>> updates = Sinks.many().multicast().directBestEffort();

  @Test
  void progressUpdatesTheSignalAndCompletionStopsTheSubscription() {
    var service = service();
    var progress = new ValueSignal<>(0f);
    var completed = new AtomicInteger();
    var tracking = service.addDownloadTrackListener(42, progress::set, completed::incrementAndGet);

    emit(event(99, 1f), event(42, 0.5f));
    assertEquals(0.5f, progress.peek());
    assertEquals(0, completed.get());

    emit(event(42, 1f), event(42, 1f));
    assertEquals(1f, progress.peek());
    assertEquals(1, completed.get());
    assertTrue(tracking.isDisposed());
    assertEquals(0, updates.currentSubscriberCount());
  }

  @Test
  void disposingTrackingDoesNotCancelOtherObserversOrDeliverLateUpdates() {
    var service = service();
    var detached = new ValueSignal<>(0f);
    var active = new ValueSignal<>(0f);
    var tracking = service.addDownloadTrackListener(42, detached::set, () -> fail("Detached observer completed"));
    var remaining = service.addDownloadTrackListener(42, active::set, () -> {});
    tracking.dispose();
    emit(event(42, 0.75f));
    assertEquals(0f, detached.peek());
    assertEquals(0.75f, active.peek());
    remaining.dispose();
  }

  private MangaService service() {
    var client = mock(DownloadClient.class);
    when(client.trackDownloads()).thenReturn(updates.asFlux());
    return new MangaService(null, client, null);
  }

  private void emit(DownloadChangeEvent... events) {
    assertEquals(Sinks.EmitResult.OK, updates.tryEmitNext(List.of(events)));
  }

  private static DownloadChangeEvent event(int chapterId, float progress) {
    return new DownloadChangeEvent(progress, "DOWNLOADING", new EnqueuedChapter(chapterId));
  }
}
