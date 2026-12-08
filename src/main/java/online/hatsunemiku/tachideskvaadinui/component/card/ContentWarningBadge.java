/*
 * This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at https://mozilla.org/MPL/2.0/.
 */

package online.hatsunemiku.tachideskvaadinui.component.card;

import com.vaadin.flow.component.dependency.CssImport;
import com.vaadin.flow.component.html.Span;
import java.util.Optional;

@CssImport("./css/components/content-warning-badge.css")
public final class ContentWarningBadge extends Span {

  private ContentWarningBadge(String label, String tooltip, boolean mixed) {
    super(label);
    addClassName("content-warning-badge");
    if (mixed) {
      addClassName("content-warning-badge-mixed");
    }
    getElement().setAttribute("title", tooltip);
  }

  public static Optional<ContentWarningBadge> forExtension(String warning) {
    if ("NSFW".equals(warning)) {
      return Optional.of(new ContentWarningBadge("NSFW", "Suwayomi marks this extension as NSFW", false));
    }
    if ("MIXED".equals(warning)) {
      return Optional.of(new ContentWarningBadge("Mixed", "This extension can contain both safe and NSFW content", true));
    }
    return Optional.empty();
  }
}
