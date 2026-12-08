package online.hatsunemiku.tachideskvaadinui.component.card;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class ContentWarningBadgeTest {

  @Test
  void extensionLabelsDistinguishNsfwFromMixed() {
    assertEquals("NSFW", ContentWarningBadge.forExtension("NSFW").orElseThrow().getText());
    assertEquals("Mixed", ContentWarningBadge.forExtension("MIXED").orElseThrow().getText());
    assertTrue(ContentWarningBadge.forExtension("SAFE").isEmpty());
    assertTrue(ContentWarningBadge.forExtension(null).isEmpty());
    assertTrue(ContentWarningBadge.forExtension("UNKNOWN").isEmpty());
  }
}
