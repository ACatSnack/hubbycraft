package hubbycraft.packs;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Optional;
import java.util.stream.Stream;

import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.FilePackResources;
import net.minecraft.server.packs.PackLocationInfo;
import net.minecraft.server.packs.PackSelectionConfig;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.event.AddPackFindersEvent;

/**
 * Keeps the modpack's resource packs switched on:
 *  - the packs bundled inside this jar (resourcepacks/ in the jar), and
 *  - the downloaded packs that the sync puts in the game's resourcepacks folder.
 * All of them are "required", so they stay active and cannot be switched off in the pack screen.
 * Pack order (lowest to highest priority) follows the pack ids, which are sorted alphabetically.
 */
@Mod("hubbycraft_packs")
public class HubbycraftPacks {
    public static final String MOD_ID = "hubbycraft_packs";

    /** {file name prefix, id suffix, title}: the newest matching .zip in resourcepacks/ is used. */
    private static final String[][] DOWNLOADED = {
        {"Fluid & Foolish", "1_fluid_foolish", "Fluid & Foolish"},
        {"LowOnFire", "2_low_on_fire", "Low On Fire"},
        {"Recolourful Containers DARK", "3_recolourful_containers_dark", "Recolourful Containers (dark)"},
    };

    public HubbycraftPacks(IEventBus modBus) {
        modBus.addListener(HubbycraftPacks::onAddPackFinders);
    }

    private static void onAddPackFinders(AddPackFindersEvent event) {
        if (event.getPackType() != PackType.CLIENT_RESOURCES) return;
        event.addRepositorySource(HubbycraftPacks::loadDownloadedPacks);
        add(event, "ipn_dark_buttons", "Hubbycraft: dark buttons");
        add(event, "lootr_quiet", "Hubbycraft: quiet Lootr");
    }

    private static void add(AddPackFindersEvent event, String folder, String title) {
        event.addPackFinders(
            ResourceLocation.fromNamespaceAndPath(MOD_ID, "resourcepacks/" + folder),
            PackType.CLIENT_RESOURCES,
            Component.literal(title),
            PackSource.BUILT_IN,
            true,                    // always active
            Pack.Position.TOP);
    }

    private static void loadDownloadedPacks(java.util.function.Consumer<Pack> consumer) {
        Path dir = FMLPaths.GAMEDIR.get().resolve("resourcepacks");
        if (!Files.isDirectory(dir)) return;
        for (String[] entry : DOWNLOADED) {
            Path zip = newestZip(dir, entry[0]);
            if (zip == null) continue;                       // not downloaded (yet): skip quietly
            PackLocationInfo info = new PackLocationInfo(
                MOD_ID + "/" + entry[1], Component.literal(entry[2]), PackSource.BUILT_IN, Optional.empty());
            Pack pack = Pack.readMetaAndCreate(
                info, new FilePackResources.FileResourcesSupplier(zip), PackType.CLIENT_RESOURCES,
                new PackSelectionConfig(true, Pack.Position.TOP, false));
            if (pack != null) consumer.accept(pack);
        }
    }

    private static Path newestZip(Path dir, String prefix) {
        try (Stream<Path> files = Files.list(dir)) {
            return files.filter(Files::isRegularFile)
                .filter(p -> p.getFileName().toString().startsWith(prefix) && p.getFileName().toString().endsWith(".zip"))
                .max((a, b) -> a.getFileName().toString().compareTo(b.getFileName().toString()))
                .orElse(null);
        } catch (IOException e) {
            return null;
        }
    }
}
